from typing import Any
import numpy
from AbstractHeatTransfer import AbstractTubeHeatTransfer, AbstractPlateHeatTransfer
from Flows import AbstractFlow
from Geometry import AbstractGeometry


class TubeHeatTransferConvection(AbstractTubeHeatTransfer):
    def _calculate_flow_speed(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow, geometry: AbstractGeometry,
                              value: str) -> float | Any:
        """Расчет скорости потока"""
        if value == 'cold':
            return cold_flow.mass_flow / (cold_flow.des * geometry.n_fact * geometry.area_single_tube)
        elif value == 'hot':
            return hot_flow.mass_flow / (hot_flow.des * geometry.area_intertubular)
        return None

    def _calculate_reynolds(self, geometry: AbstractGeometry,
                            cold_flow: AbstractFlow,
                            hot_flow: AbstractFlow, value: str) -> float | Any:
        """Расчет числа Рейнольдса для потока"""
        if value == 'cold':
            return (cold_flow.speed * geometry.d_in) / cold_flow.vis
        elif value == 'hot':
            return (hot_flow.speed * geometry.hyd_d) / hot_flow.vis

    def _check_reynolds(self, reynolds: float):
        if reynolds < 2300:
            # ламинарный
            flow_type = 'ламинарный'
        elif reynolds > 2300:
            # турбулентный режим
            flow_type = 'турбулентный'
        return flow_type

    def _calculate_nusselt_cold(self, cold_flow: AbstractFlow) -> float | Any:
        """Расчет числа Нуссельта для холодного потока"""
        if cold_flow.flow_type == 'ламинарный':
            return 0.15 * cold_flow.reynolds ** 0.33 * cold_flow.prndl ** 0.43
        elif cold_flow.flow_type == 'турбулентный':
            # турбулентный режим
            return 0.023 * cold_flow.reynolds ** 0.8 * cold_flow.prndl ** 0.43
        return None

    def _calculate_nusselt_hot(self, hot_flow: AbstractFlow) -> float | Any:
        """Расчет числа Нуссельта для горячего потока"""
        if hot_flow.flow_type == 'ламинарный':
            return 0.015 * hot_flow.reynolds ** 0.33 * hot_flow.prndl ** 0.43
        elif hot_flow.flow_type == 'турбулентный':
            return 0.021 * hot_flow.reynolds ** 0.8 * hot_flow.prndl ** 0.43
        return None

    def _calculate_alpha(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                         geometry: AbstractGeometry, value: str) -> float | Any:
        """Расчет коэффициента теплоотдачи для холодного потока"""
        if value == 'cold':
            return (cold_flow.nusselt * cold_flow.cond) / geometry.d_in
        elif value == 'hot':
            return (hot_flow.nusselt * hot_flow.cond) / geometry.d_out
        return None

    def _calculate_heat_transfer_coefficient(self, alpha_cold: float, alpha_hot: float,
                                             geometry: AbstractGeometry) -> float:
        """Расчет коэффициента теплопередачи"""
        return ((1 / alpha_hot) + (geometry.delta / geometry.cond_w) + (1 / alpha_cold)) ** -1

    def _calculate_tube_length(self, geometry: AbstractGeometry) -> float:
        """Расчет длины труб"""
        return geometry.heat_area / (numpy.pi * geometry.d_out * geometry.n_fact * geometry.passes_cold)


class PlateHeatTransferConvection(AbstractPlateHeatTransfer):
    pass
