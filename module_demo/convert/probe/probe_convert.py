"""
探针 Convert
===========
Role: DO ↔ VO 数据转换
Deps: ProbeRespVO / ProbeDO
Called-by: ProbeServiceImpl
"""

from module_demo.controller.admin.probe.vo.probe_resp_vo import ProbeRespVO
from module_demo.dal.dataobject.probe.probe_do import ProbeDO


class ProbeConvert:
    """探针数据转换（纯静态方法，禁止实例状态）"""

    @staticmethod
    def convert(probe_do: ProbeDO) -> ProbeRespVO:
        """单个 DO → RespVO"""
        return ProbeRespVO.model_validate(probe_do)

    @staticmethod
    def convert_list(probe_do_list: list[ProbeDO]) -> list[ProbeRespVO]:
        """批量 DO → RespVO"""
        return [ProbeConvert.convert(p) for p in probe_do_list]
