from abc import ABC
from Flows import ColdFlow, HotFlow, AbstractFlow
from Geometry import AbstractGeometry, Tube
from HeatTransferConvection import TubeHeatTransferConvection
from HydraulicLosses import TubeHydraulicLoss


class AbstractHeatExChanger(ABC):
    def __init__(self, geometry: AbstractGeometry,
                 cold_flow: AbstractFlow, hot_flow: AbstractFlow):
        self.geometry = geometry
        self.cold_flow = cold_flow
        self.hot_flow = hot_flow
        self.heat_transfer = None
        self.hydraulic = None

    def calculate_geometry(self):
        self.geometry._calculate_geometry_quants(self.cold_flow, self.hot_flow)

    def set_heat_transfer_mechanics(self, heat_transfer: str):
        if heat_transfer == 'convection':
            self.heat_transfer = TubeHeatTransferConvection()
        # дальнейшие реализации

    def calculate_heat_transfer(self):
        self.heat_transfer._heat_transfer_quants(self.cold_flow, self.hot_flow, self.geometry)

    def show_heat_transfer(self, ind: str):
        params = {'temp_pressure': self.heat_transfer.temp_pressure,
                  'hot_reynolds': self.hot_flow.reynolds,
                  'cold_reynolds': self.cold_flow.reynolds,
                  'hot_nusselt': self.hot_flow.nusselt,
                  'cold_nusselt': self.cold_flow.nusselt,
                  'flow_type_cold': self.cold_flow.flow_type,
                  'flow_type_hot': self.hot_flow.flow_type,
                  'cold_alpha': self.heat_transfer.cold_alpha,
                  'hot_alpha': self.heat_transfer.hot_alpha,
                  'heat_cf': self.heat_transfer.heat_cf,
                  'heat_area': self.geometry.heat_area}
        print(params[ind])

    def arrange(self, **kwargs):
        """Базовый метод компоновки, должен быть переопределён в наследниках."""
        pass

    def set_hydraulic_mechanics(self, hydraulic_type: str):
        if hydraulic_type == 'tube':
            self.hydraulic = TubeHydraulicLoss()

    def calculate_hydraulic_losses(self):
        return self.hydraulic.calculate_general_pumping_power(self.cold_flow, self.hot_flow, self.geometry)

    def show_pumping_power(self, ind: str):
        params = {'cold_pumping_power': self.hydraulic.cold_pumping_power,
                  'hot_pumping_power': self.hydraulic.hot_pumping_power,
                  'general_pumping_power': self.hydraulic.general_pumping_power}
        print(params[ind])


class TubeHeatExChanger(AbstractHeatExChanger):
    def __init__(self, geometry: Tube, cold_flow: ColdFlow, hot_flow: HotFlow):
        super().__init__(geometry, cold_flow, hot_flow)

    def arrange(self, passes_cold=None, passes_hot=None, baffles=None):
        """Изменение компоновки кожухотрубного теплообменника."""
        if passes_cold is not None:
            self.geometry.passes_cold = passes_cold
        if passes_hot is not None:
            self.geometry.passes_hot = passes_hot
        if baffles is not None:
            self.geometry.baffles = baffles
        # Пересчёт геометрии с новыми параметрами
        self.calculate_geometry()

if __name__ == "__main__":
    tube_hex = TubeHeatExChanger(Tube(0.014, 0.016, 45, passes_hot=2),
                          ColdFlow(15, 70, 68.355, 0.15, 'water'),
                          HotFlow(85, 40, 300, 4.2, 'co2'))

    # конструирование теплообменного аппарата
    tube_hex.calculate_geometry()
    tube_hex.set_heat_transfer_mechanics('convection')
    tube_hex.calculate_heat_transfer()
    tube_hex.set_hydraulic_mechanics('tube')
    tube_hex.calculate_hydraulic_losses()

    # результаты
    tube_hex.show_heat_transfer('heat_area')
    print(tube_hex.geometry.tube_length)
    tube_hex.show_pumping_power('general_pumping_power')

