from abc import ABC
from CoolProp.CoolProp import PropsSI
from descriptors import Set_Get, TemperatureProperty


class AbstractFlow(ABC):
    temperature_in = TemperatureProperty()
    temperature_out = TemperatureProperty()

    # Работа дескриптора Set_Get
    _fields = [
        'mass_flow', 'p', 'fluid', 'des', 'cp', 'cond', 'prndl', 'u', 'vis',
        'speed', 'reynolds', 'flow_type', 'nusselt', 'general_pressure_drop'
    ]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for field in cls._fields:
            if not hasattr(cls, field):  # не переопределяем уже существующие атрибуты
                setattr(cls, field, Set_Get(field))

    def __init__(self, temperature_in: float, temperature_out: float, mass_flow: float, p: float, fluid: str):
        self.temperature_in = temperature_in
        self.temperature_out = temperature_out
        self.mass_flow = mass_flow
        self.p = p
        self.fluid = fluid

        self.speed = None
        self.reynolds = None
        self.flow_type = None
        self.nusselt = None
        self.general_pressure_drop = None

        t_avg = (self.temperature_in + self.temperature_out) / 2 + 273.15
        p_si = self.p * 10 ** 6

        # плотность
        self.des = PropsSI('D', 'T', t_avg, 'P', p_si, self.fluid)

        # теплоемкость
        self.cp = PropsSI('CPMASS', 'T', t_avg, 'P', p_si, self.fluid)

        # теплопроводность
        self.cond = PropsSI('CONDUCTIVITY', 'T', t_avg, 'P', p_si, self.fluid)

        # число Прандтля
        self.prndl = PropsSI('PRANDTL', 'T', t_avg, 'P', p_si, self.fluid)

        # динамическая вязкость
        self.u = PropsSI('VISCOSITY', 'T', t_avg, 'P', p_si, self.fluid)

        # кинематическая вязкость
        self.vis = self.u / self.des

    def heat_Q(self):
        return self.mass_flow * self.cp * (self.temperature_out - self.temperature_in)


class HotFlow(AbstractFlow):
    def __init__(self, temperature_in: float,
                 temperature_out: float,
                 mass_flow: float, p: float, fluid: str):
        super().__init__(temperature_in, temperature_out, mass_flow, p, fluid)


class ColdFlow(AbstractFlow):
    def __init__(self, temperature_in: float,
                 temperature_out: float,
                 mass_flow: float, p: float, fluid: str):
        super().__init__(temperature_in, temperature_out, mass_flow, p, fluid)


if __name__ == "__main__":
    a = ColdFlow(15, 70, 68.355, 0.15, 'water')
    print(a.cp, a.cond, a.vis, a.u, a.des, a.prndl, sep='\n')
