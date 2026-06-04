import os
from typing import Optional, Any, Dict, List, Tuple
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def _get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    val = os.getenv(name, default)
    if val is None:
        return None
    val = str(val).strip()
    return val if val != "" else None

# ====== main (QA) config ======
def _main_cfg() -> Tuple[str, str, str, str]:
    api_key = _get_env("OPENAI_API_KEY")
    base = _get_env("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = _get_env("OPENAI_MODEL_ID")
    lora = _get_env("OPENAI_LORA_ID", "0") or "0"
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY")
    if not model:
        raise RuntimeError("Missing OPENAI_MODEL_ID")
    return api_key, base, model, lora

def _main_defaults() -> Tuple[str, str]:
    """
    只读取 base_url / model_id 的默认值，不要求 OPENAI_API_KEY 存在。
    用于 cluster override 的“缺省兜底”。
    """
    base = _get_env("OPENAI_BASE_URL", "https://api.openai.com/v1") or "https://api.openai.com/v1"
    model = _get_env("OPENAI_MODEL_ID") or ""
    return base, model

# ====== cluster (optional override) config ======
def _cluster_cfg() -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str], bool]:
    enabled_raw = (_get_env("CLUSTER_LLM_ENABLED", "true") or "true").lower()
    enabled = enabled_raw not in ("0", "false", "no", "off")

    api_key = _get_env("CLUSTER_AI_KEY")
    base = _get_env("CLUSTER_BASE_URL")  # optional
    model = _get_env("CLUSTER_MODEL")    # optional
    lora = _get_env("CLUSTER_LORA_ID")   # optional（你需要的话）
    return api_key, base, model, lora, enabled

# ====== client cache ======
_CLIENT_CACHE: Dict[Tuple[str, str], OpenAI] = {}

def _get_client(api_key: str, base_url: str) -> OpenAI:
    key = (api_key, base_url)
    c = _CLIENT_CACHE.get(key)
    if c is None:
        c = OpenAI(api_key=api_key, base_url=base_url)
        _CLIENT_CACHE[key] = c
    return c

def call_llm_with(
    *,
    api_key: str,
    base_url: str,
    model_id: str,
    lora_id: str = "0",
    messages: List[Dict[str, Any]],
    temperature: float = 0.7,
    max_tokens: int = 2048,
    use_stream: bool = False,
    extra_body: Optional[Dict[str, Any]] = None,
) -> str:
    if extra_body is None:
        extra_body = {}

    client = _get_client(api_key, base_url)
    req_kwargs: Dict[str, Any] = dict(
        model=model_id,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=use_stream,
        extra_body=extra_body,
    )
    if str(lora_id or "0") != "0":
        req_kwargs["extra_headers"] = {"lora_id": str(lora_id)}
    if use_stream:
        req_kwargs["stream_options"] = {"include_usage": True}

    resp = client.chat.completions.create(**req_kwargs)  # type: ignore[arg-type]

    if not use_stream:
        return resp.choices[0].message.content or ""

    full = ""
    for chunk in resp:
        if hasattr(chunk.choices[0].delta, "content") and chunk.choices[0].delta.content:
            full += chunk.choices[0].delta.content
    return full

# ====== keep your original QA entrypoints ======
def call_llm(messages, temperature=0.7, max_tokens=2048, use_stream=False, extra_body=None) -> str:
    api_key, base, model, lora = _main_cfg()
    return call_llm_with(
        api_key=api_key,
        base_url=base,
        model_id=model,
        lora_id=lora,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        use_stream=use_stream,
        extra_body=extra_body,
    )

def chat_once(user_prompt, system_prompt=None) -> str:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    return call_llm(messages)

# ====== NEW: override + fallback for cluster labeling ======
def call_llm_fallback(
    messages,
    *,
    temperature: float = 0.2,
    max_tokens: int = 512,
    extra_body: Optional[Dict[str, Any]] = None,
) -> Tuple[Optional[str], str]:
    """
    返回 (content, used)
    used:
      - "cluster_key"：使用 CLUSTER_AI_KEY 成功
      - "main_key"：cluster 失败或未配，回退 OPENAI_API_KEY 成功
      - "none"：两者都失败或 disabled
    """
    cluster_key, cluster_base, cluster_model, cluster_lora, enabled = _cluster_cfg()
    if not enabled:
        return None, "none"

    # 1) try cluster override (do NOT require OPENAI_API_KEY)
    if cluster_key:
        try:
            main_base, main_model = _main_defaults()
            base_url = (cluster_base or main_base)
            model_id = (cluster_model or main_model)
            if not model_id:
                raise RuntimeError("Missing CLUSTER_MODEL (and OPENAI_MODEL_ID is empty).")

            content = call_llm_with(
                api_key=cluster_key,
                base_url=base_url,
                model_id=model_id,
                lora_id=(cluster_lora or "0"),
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                use_stream=False,
                extra_body=extra_body,
            )
            return content, "cluster_key"
        except Exception as e:
            if os.getenv("LLM_DEBUG") == "true":
                print("cluster llm failed:", type(e).__name__, str(e)[:180])
            # continue fallback

    # 2) fallback to main key
    try:
        main_key, main_base, main_model, main_lora = _main_cfg()
        content = call_llm_with(
            api_key=main_key,
            base_url=main_base,
            model_id=main_model,
            lora_id=main_lora,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            use_stream=False,
            extra_body=extra_body,
        )
        return content, "main_key"
    except Exception as e:
        if os.getenv("LLM_DEBUG") == "true":
            print("main llm failed:", type(e).__name__, str(e)[:180])
        return None, "none"
