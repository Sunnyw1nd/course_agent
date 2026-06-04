import os
from dotenv import dotenv_values

env = dotenv_values(".env")
for k, v in env.items():
    if k and v is not None:
        # 生成适合 cmd 的 set 命令
        print(f'set "{k}={v}"')