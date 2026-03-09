class Set_Get:
    """Простой дескриптор без валидации"""
    def __init__(self, name=None):
        self.name = name
        self.private_name = f"_{name}" if name else None

    def __set_name__(self, owner, name):
        if self.name is None:
            self.name = name
            self.private_name = f"_{name}"
        # Если имя уже задано через конструктор, не меняем

    def __get__(self, obj, obj_type=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name, None)

    def __set__(self, obj, value):
        setattr(obj, self.private_name, value)


class TemperatureProperty(Set_Get):
    """Дескриптор для температуры с проверкой на положительность"""

    def __set__(self, obj, value):
        if value < 0:
            raise ValueError('Температура не может быть отрицательной')
        super().__set__(obj, value)
