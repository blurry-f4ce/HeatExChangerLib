from abc import ABC
import numpy
import numpy as np
from Flows import AbstractFlow
from descriptors import Set_Get
import scipy.optimize as opt


class AbstractGeometry(ABC):
    heat_area = Set_Get()

    def __init__(self, *args):
        heat_area = None

    def _calculate_geometry_quants(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow):
        pass


class Tube(AbstractGeometry):
    # Работа дескриптора Set_Get
    _fields = [
        'd_in', 'd_out', 's', 'delta', 'k', 'cond_w', 'n_passes', 'roughness',
        'area_single_tube', 'hexagon_count', 'n_fact', 'd_inside',
        'area_intertubular', 'hyd_d', 'tube_length', 'baffles', 'baffle_angle'
    ]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for field in cls._fields:
            if not hasattr(cls, field):
                setattr(cls, field, Set_Get(field))

    def __init__(self, d_in: float, d_out: float,
                 cond_w: float, s: float = 0.021, delta: float = 0.001, k: float = 0.032,
                 passes_cold: int = 1, passes_hot: int = 1, baffles: int = 0, roughness: float = 0.00015):
        super().__init__()
        self.d_in = d_in
        self.d_out = d_out
        self.s = s
        self.delta = delta
        self.k = k
        self.cond_w = cond_w
        self.passes_cold = passes_cold
        self.passes_hot = passes_hot
        self.baffles = baffles
        self.roughness = roughness

        self.area_single_tube = None
        self.hexagon_count = None
        self.n_fact = None
        self.d_inside = None
        self.area_intertubular = None
        self.hyd_d = None
        self.tube_length = None
        self.baffle_angle = None

    def _calculate_geometry_quants(self, cold_flow: AbstractFlow, hot_flow: AbstractFlow):
        super()._calculate_geometry_quants(cold_flow, hot_flow)

        """ Площадь поперечного сечения одной трубки """
        self.area_single_tube = self._calculate_area_single_tube()

        """ Количество шестиугольных пучков труб """
        self.hexagon_count = self._calculate_hexagon_count(cold_flow)

        """ Фактическое количество труб """
        self.n_fact = self._calculate_n_fact()

        """ Диаметр кожуха """
        self.d_inside = self._calculate_d_inside()

        """ Площадь проходного сечения трубного пространства """
        self.area_intertubular = self._calculate_area_intertubular()

        """ Гидравлический диаметр межтрубного пространства """
        self.hyd_d = self._calculate_hyd_d()

        """ Угол сегментной перегородки (при условии, что они существуют) """
        if self.baffles > 0:
            self.baffle_angle = self._calculate_baffle_angle()

    def _calculate_area_single_tube(self):
        return (numpy.pi * self.d_in ** 2) / 4

    def _calculate_hexagon_count(self, flow: AbstractFlow) -> float:
        n = (flow.mass_flow /
             (flow.des * 0.12 * self.area_single_tube))

        def binary(x) -> float:
            discriminant = 3 ** 2 - 4 * 3 * (1 - x)
            x1 = (-3 + np.sqrt(discriminant)) / (2 * 3)
            return x1

        return np.ceil(binary(n))

    def _calculate_n_fact(self) -> float:
        return 1 + 3 * self.hexagon_count + 3 * self.hexagon_count ** 2

    def _calculate_d_inside(self) -> float:
        return (2 * self.hexagon_count + 1) * self.s + 2 * self.k

    def _calculate_area_intertubular(self) -> float:
        return numpy.pi * (self.d_inside ** 2 - self.d_out ** 2 * self.n_fact) / (4 * self.passes_hot)

    def _calculate_hyd_d(self) -> float:
        return (self.d_inside ** 2 - self.d_out ** 2 * self.n_fact) / (
                self.d_inside + self.d_out * self.n_fact)

    def _calculate_baffle_angle(self):
        """ Коэффициент заполнения трубной плиты """
        psi = self.n_fact * 2 * self.s ** 2 * (np.sin(np.radians(60)) / (numpy.pi * self.d_inside ** 2 * 0.25))
        """ Отношение шага между трубками к их наружному диаметру """
        beta = self.s / self.d_out
        """ Степень заполнения сечения трубками в продольном потоке """
        x = (numpy.pi * psi) / (4 * beta ** 2 * np.sin(np.radians(60)))
        """ Центральный угол сегментной перегородки """

        def ang(y):
            y_rad = np.radians(y)
            balance = ((((3.14 * self.d_inside ** 2) / 4) * (y / 360) -
                        (self.d_inside ** 2 / 8) * np.sin(y_rad)) *
                       (1 - x))
            return self.area_intertubular - balance

        y_start = 360
        return opt.fsolve(ang, y_start)[0] % 360



class Plate(AbstractGeometry):
    def __init__(self, a: float, b: float):
        super().__init__()
        self.a = a
        self.b = b
