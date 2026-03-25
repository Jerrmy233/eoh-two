import os


# ---------------------------------------------------------------------------
# TxtUtil — 文本文件读取工具
# 对应 Java 版 com.dam.utils.TxtUtil
# ---------------------------------------------------------------------------

MAX_FILE_SIZE = 1024 * 512  # 512 KB


def read(file_path: str, charset: str = "utf-8") -> str:
    """
    读取文本文件内容。

    :param file_path: 文件路径（字符串）
    :param charset:   编码，默认 utf-8
    :return: 文件内容字符串
    :raises Exception: 文件过大时抛出异常
    """
    file_size = os.path.getsize(file_path)
    if file_size > MAX_FILE_SIZE:
        raise Exception(f"File too large to read! size={file_size}")

    with open(file_path, "r", encoding=charset) as f:
        return f.read()
