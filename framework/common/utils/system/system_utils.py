"""
系统工具类
=========
Role: 获取本机对外 IP 地址（UDP probe + gethostname 备用）
Deps: starter_di
Called-by: starter_database / 雪花算法
"""
import socket

from framework.starter_di.decorators.components import util


@util
class SystemUtils:
    """系统工具类"""

    @staticmethod
    def get_host_ip() -> str:
        """
        获取本机对外通信的 IP 地址。

        优先使用 UDP 方式连接 DNS 服务器 (8.8.8.8)，不会真正发送数据，
        但能获取到系统选择的路由接口 IP，比 gethostname 更准确。
        如果失败，会尝试备用方法。

        Returns:
            str: 本机 IP 地址

        Raises:
            RuntimeError: 当所有方法都失败时抛出异常
        """
        # 方法1: 通过连接外部服务器获取路由接口 IP（最准确）
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                # 不需要实际连接成功，只需路由可达
                s.connect(('8.8.8.8', 80))
                ip = s.getsockname()[0]
                # 确保不是回环地址
                if ip and ip != '127.0.0.1':
                    return ip
        except Exception:
            pass

        # 方法2: 通过主机名获取 IP（备用方法）
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            # 确保不是回环地址
            if ip and ip != '127.0.0.1':
                return ip
        except Exception:
            pass

        # 方法3: 尝试获取所有网络接口的 IP
        try:
            hostname = socket.gethostname()
            # 尝试获取所有 IP 地址
            addrs = socket.getaddrinfo(hostname, None)
            for addr in addrs:
                ip = addr[4][0]
                # 跳过回环地址和 IPv6
                if ip and ip != '127.0.0.1' and '.' in ip:
                    return ip
        except Exception:
            pass

        # 所有方法都失败，抛出异常而不是返回误导性的 127.0.0.1
        raise RuntimeError(
            "无法获取本机对外 IP 地址。请检查网络配置或手动指定 IP 地址。"
        )
