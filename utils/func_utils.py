# REQUIREMENTS:
# pydantic

import hashlib
import inspect
import json
import types
from typing import Callable, Any

from pydantic import BaseModel


def is_async(func: Callable) -> bool:
    """Inspect function or wrapped function to see if it is async."""
    return inspect.iscoroutinefunction(func) or (
        hasattr(func, "__wrapped__") and inspect.iscoroutinefunction(func.__wrapped__)
    )

HASH_ALGO = hashlib.md5

def get_stable_hash(obj: Any) -> str:
    """
    生成对象的稳定哈希值。
    """

    def _do_hash(data_str: str) -> str:
        return HASH_ALGO(data_str.encode('utf-8')).hexdigest()

    if obj is None:
        if HASH_ALGO is hashlib.md5:
            return "0" * 32
        elif HASH_ALGO is hashlib.sha256:
            return "0" * 64
        else:
            return hashlib.md5(b'None').hexdigest()

    # 1. 递归处理列表/元组
    if isinstance(obj, (list, tuple)):
        # 递归调用自己，保证内部元素也是用同样的算法处理的
        hashes = [get_stable_hash(item) for item in obj]
        return _do_hash("".join(hashes))

    # 2. 递归处理字典
    if isinstance(obj, dict):
        keys = sorted(obj.keys())
        content = "".join([str(k) + get_stable_hash(obj[k]) for k in keys])
        return _do_hash(content)

    # 3. 处理函数 (字节码)
    if isinstance(obj, (types.FunctionType, types.MethodType)):
        code = obj.__code__
        # 提取核心特征
        # 核心特征：字节码指令、常量、变量名、默认参数
        core_feature = (
            code.co_code,
            code.co_consts,
            code.co_names,  # 全局变量名引用
            code.co_varnames, # 局部变量名
            obj.__defaults__ # 默认参数值
            # 如果涉及闭包(closure)，严谨点其实还要加 code.co_freevars 和 obj.__closure__
            # 但对于普通管道逻辑，通常不需要这么深
        )
        return _do_hash(str(core_feature))

    # 4. 如果是 Pydantic Model 类或实例：Hash 它的 Schema
    # 如果字段定义变了，Schema 就会变
    if isinstance(obj, type) and issubclass(obj, BaseModel):
        return _do_hash(json.dumps(obj.model_json_schema(), sort_keys=True))
    if isinstance(obj, BaseModel):
        return _do_hash(obj.model_dump_json(exclude_defaults=False))

    # 5. 兜底
    return _do_hash(str(obj))