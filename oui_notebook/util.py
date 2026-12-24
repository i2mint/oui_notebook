import json

from IPython.display import display, Javascript

class ModuleNotFoundIgnore:
    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        return exc_type is not None and issubclass(exc_type, ModuleNotFoundError)


class ModuleNotFoundManager:
    """(Context) managing ModuleNotFoundErrors (ignore, log, or other creative uses...)

    Only ModuleNotFoundErrors: any other error of the block is raised.

    Specifying no arguments will result in ignoring whole block silently

    >>> with ModuleNotFoundManager():
    ...     import i_do_not_exist

    Specifying a message will result in calling the log_func (default is ``print``) with msg as the argument.

    >>> with ModuleNotFoundManager("That module does not exist"):
    ...     import i_do_not_exist.either
    That module does not exist

    """

    def __init__(self, msg=None, log_func=print):
        self.msg = msg
        self.log_func = log_func

    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None and issubclass(exc_type, ModuleNotFoundError):
            if self.msg is not None:
                self.log_func(self.msg)
            return True
        return False


def set_js_var(key: str, val):
    return Javascript(f'if (!window.otosense) {{ window.otosense = {{}}; }}\n' +
                      f'window.otosense["{key}"] = JSON.parse(\'{json.dumps(val)}\');')
