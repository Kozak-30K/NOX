
from controllers.base_controller import BaseController


try:
    controller = BaseController()

except TypeError as error:
    print("PASS: Abstract controller cannot be instantiated.")
    print(error)

