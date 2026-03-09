from abc import ABC
import numpy as np
from Flows import AbstractFlow
from Geometry import AbstractGeometry
from descriptors import Set_Get


class AbstractHeatTransfer(ABC):
    temp_pressure = Set_Get()
    cold_alpha = Set_Get()
    hot_alpha = Set_Get()
    heat_cf = Set_Get()

    def __init__(self):
        self.temp_pressure = None
        self.cold_alpha = None
        self.hot_alpha = None
        self.heat_cf = None

    def _heat_transfer_quants(self,
                             cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                             geometry: AbstractGeometry):
        print('The heat transfer has been calculated')

    def _temp_pressure_calculate(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow):
        return ((hot_flow.temperature_out - cold_flow.temperature_in) - (
                hot_flow.temperature_in - cold_flow.temperature_out)) / np.log(
            (hot_flow.temperature_out - cold_flow.temperature_in) / (
                    hot_flow.temperature_in - cold_flow.temperature_out))

    def _calculate_heat_transfer_coefficient(self, alpha_cold: float, alpha_hot: float,
                                             geometry: AbstractGeometry) -> float:
        pass

    def _calculate_heat_area(self, cold_flow: AbstractFlow, temp_pressure: float, heat_cf: float):
        return cold_flow.heat_Q() / (temp_pressure * heat_cf)


class AbstractTubeHeatTransfer(AbstractHeatTransfer):
    def _heat_transfer_quants(self,
                             cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                             geometry: AbstractGeometry):
        super()._heat_transfer_quants(cold_flow, hot_flow, geometry)

        """ Интегральный температурный напор """
        self.temp_pressure = self._temp_pressure_calculate(cold_flow, hot_flow)

        """ Скорости и рейнольдсы потоков """
        if cold_flow.speed is None:
            cold_flow.speed = self._calculate_flow_speed(cold_flow, hot_flow, geometry, 'cold')
        if hot_flow.speed is None:
            hot_flow.speed = self._calculate_flow_speed(cold_flow, hot_flow, geometry, 'hot')
        cold_flow.reynolds = self._calculate_reynolds(geometry, cold_flow, hot_flow, 'cold')
        hot_flow.reynolds = self._calculate_reynolds(geometry, cold_flow, hot_flow, 'hot')

        """ Виды потоков """
        cold_flow.flow_type = self._check_reynolds(cold_flow.reynolds)
        hot_flow.flow_type = self._check_reynolds(hot_flow.reynolds)

        """ Расчёт нуссельтов """
        # cold_flow.nusselt = self._calculate_nusselt_cold(cold_flow)
        # hot_flow.nusselt = self._calculate_nusselt_hot(hot_flow, geometry)
        cold_flow.nusselt = self._calculate_nusselt_cold(cold_flow)
        hot_flow.nusselt = self._calculate_nusselt_hot(hot_flow)

        """ Расчет коэффициентов теплоотдачи """
        self.cold_alpha = self._calculate_alpha(cold_flow, hot_flow, geometry,
                                                'cold')
        self.hot_alpha = self._calculate_alpha(cold_flow, hot_flow, geometry,
                                               'hot')

        """ Коэффициент теплопередачи """
        self.heat_cf = self._calculate_heat_transfer_coefficient(self.cold_alpha, self.hot_alpha, geometry)

        """ Площадь теплообмена """
        geometry.heat_area = self._calculate_heat_area(cold_flow, self.temp_pressure, self.heat_cf)

        """ Длина трубы """
        geometry.tube_length = self._calculate_tube_length(geometry)

    def _calculate_flow_speed(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow, geometry: AbstractGeometry,
                              value: str) -> float:
        pass

    def _calculate_reynolds(self, geometry: AbstractGeometry,
                            cold_flow: AbstractFlow,
                            hot_flow: AbstractFlow, value: str) -> float:
        pass

    def _check_reynolds(self, reynolds: float):
        pass

    def _calculate_nusselt_cold(self, cold_flow: AbstractFlow) -> float:
        pass

    def _calculate_nusselt_hot(self, hot_flow: AbstractFlow) -> float:
        pass

    def _calculate_alpha(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                         geometry: AbstractGeometry, value: str) -> float:
        pass

    def _calculate_tube_length(self, geometry: AbstractGeometry) -> float:
        pass


class AbstractPlateHeatTransfer(AbstractHeatTransfer):
    pass
