''' Base class '''


class BaseRegister:
    @staticmethod
    def register_as(instance, attr_name: str):
        def decorator(func):
            setattr(instance, attr_name, func)
            return func
        return decorator
