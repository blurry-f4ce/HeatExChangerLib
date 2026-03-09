from abc import ABC
from Flows import AbstractFlow
from Geometry import AbstractGeometry
from descriptors import Set_Get


class AbstractHydraulicLoss(ABC):
    cold_pumping_power = Set_Get()
    hot_pumping_power = Set_Get()
    general_pumping_power = Set_Get()

    def __innit__(self):
        self.cold_pumping_power = None
        self.hot_pumping_power = None
        self.general_pumping_power = None

    def calculate_general_pumping_power(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                                        geometry: AbstractGeometry):
        pass

    def _calculate_friction_pressure_drop(self, *args):
        pass

    def _calculate_local_pressure_drop(self, *args):
        pass

    def calculate_pumping_power(self, flow: AbstractFlow, eff=1):
        return (flow.mass_flow * flow.general_pressure_drop) / (flow.des * eff)


class TubeHydraulicLoss(AbstractHydraulicLoss):
    def __init__(self):
        super().__init__()

    def calculate_general_pumping_power(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow,
                                        geometry: AbstractGeometry):
        super().calculate_general_pumping_power(cold_flow, hot_flow, geometry)

        # Трубное пространство
        """ Падение давления на местных сопротивлениях """
        local_pressure_drop_cold = self._calculate_local_pressure_drop(cold_flow)

        """ Коэффициент сопротивления трения """
        friction_resistance = self._calculate_friction_resistance(cold_flow, geometry)

        """ Падение давления на трение """
        friction_pressure_drop = self._calculate_friction_pressure_drop(cold_flow, geometry, friction_resistance)

        """ Общий перепад давления в трубном пространстве """
        cold_flow.general_pressure_drop = friction_pressure_drop + local_pressure_drop_cold

        """ Мощность на прокачку холодного теплоносителя """
        self.cold_pumping_power = self.calculate_pumping_power(cold_flow)

        # Межтрубное пространство
        """ Падение давления на местных сопротивлениях """
        local_pressure_drop_hot = self._calculate_local_pressure_drop(hot_flow)

        # При наличии перегородок
        if geometry.baffles > 0:
            """ Потери давления обусловленные сопротивлением трения при обтекании пучка труб между перегородками """
            pressure_drop_of_friction_resistance_between_baffles = self._calculate_pressure_drop_of_friction_resistance_between_buffles(
                hot_flow, geometry)

            """ Потери давления обусловленные сопротивлением трения при продольном обтекании труб в сечении, где установлена перегородка """
            pressure_drop_of_friction_resistance_around_tubes_where_baffles = self._calculate_pressure_drop_of_friction_resistance_around_tubes_where_baffles(
                hot_flow, geometry)
        else:
            pressure_drop_of_friction_resistance_between_baffles = 0
            pressure_drop_of_friction_resistance_around_tubes_where_baffles = 0

        """ Общий перепад давления в межтрубном пространстве """
        hot_flow.general_pressure_drop = local_pressure_drop_hot + pressure_drop_of_friction_resistance_between_baffles + pressure_drop_of_friction_resistance_around_tubes_where_baffles

        """ Мощность на прокачку горячего теплоносителя """
        self.hot_pumping_power = self.calculate_pumping_power(hot_flow)

        """ Общая мощность теплоносителей на прокачку """
        self.general_pumping_power = self.cold_pumping_power + self.hot_pumping_power

    def _calculate_local_pressure_drop(self, flow: AbstractFlow):
        return 10.5 * ((flow.des * flow.speed ** 2) / 2)  # заглушка

    # Методы используемые для подсчета перепада давления в трубном пространстве
    def _calculate_friction_resistance(self, cold_flow: AbstractFlow, geometry: AbstractGeometry):
        if cold_flow.flow_type == 'ламинарный':
            return 64 / cold_flow.reynolds
        else:
            return 0.11 * (geometry.roughness / geometry.d_in + 68 / cold_flow.reynolds) ** 0.25

    def _calculate_friction_pressure_drop(self, cold_flow: AbstractFlow, geometry: AbstractGeometry,
                                          friction_resistance: float):
        return friction_resistance * (
                (geometry.tube_length * cold_flow.des * cold_flow.speed ** 2) / (geometry.d_in * 2))

    # Методы используемые для подсчета перепада давления в трубном пространстве
    def _calculate_pressure_drop_of_friction_resistance_between_buffles(self, hot_flow: AbstractFlow,
                                                                        geometry: AbstractGeometry):
        ksi = 313.5 * hot_flow.reynolds ** -0.7808 + 0.2217
        return (2 * (geometry.hexagon_count) + 1) * (
                geometry.baffles + 1) * ksi * 0.5 * hot_flow.des * hot_flow.speed ** 2

    def _calculate_pressure_drop_of_friction_resistance_around_tubes_where_baffles(self, hot_flow: AbstractFlow,
                                                                                   geometry: AbstractGeometry):
        longitudinal_speed = hot_flow.speed * (360 / geometry.baffle_angle)
        return 0.2 * geometry.baffles * ((hot_flow.des * longitudinal_speed) / 2)
