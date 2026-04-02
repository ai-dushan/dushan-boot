"""
文件工具类
=========
Role: 临时文件创建 + UploadFile 读取
Deps: starter_di / aiofiles
Called-by: 导入/上传 Service
"""

import os
import tempfile

from fastapi import UploadFile

from framework.starter_di.decorators.components import util


@util
class FileUtils:
    """文件工具类"""

    async def create_temp_file(
        self,
        content: str | bytes | None = None,
        encoding: str = "utf-8",
        suffix: str = ".tmp",
    ) -> str:
        """创建临时文件并写入内容，返回文件绝对路径"""
        fd, path = tempfile.mkstemp(suffix=suffix)

        try:
            if content is not None:
                with os.fdopen(fd, "wb") as f:
                    if isinstance(content, str):
                        f.write(content.encode(encoding))
                    else:
                        f.write(content)
            else:
                os.close(fd)

            return path

        except Exception as e:
            try:
                os.close(fd)
            except OSError:
                pass
            if os.path.exists(path):
                os.unlink(path)
            raise IOError(f"Failed to create temp file: {e}") from e

    async def read_upload_file_text(
        self, file: UploadFile, encoding: str = "utf-8"
    ) -> str:
        """读取 FastAPI UploadFile 内容并解码为字符串"""
        content = await file.read()
        try:
            return content.decode(encoding)
        except UnicodeDecodeError as e:
            raise ValueError(f"文件编码错误，无法解码为 {encoding}") from e
