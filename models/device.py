from dataclasses import dataclass
from datetime import datetime

@dataclass 
class Device:

    ip:str
    mac:str
    first_seen:str = ""

    def __post_init__(self):
        if not self.first_seen:
            self.first_seen = datetime.now().isoformat(timespec = "seconds")


