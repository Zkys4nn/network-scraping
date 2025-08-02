import re

def convert_to_kbps(value_str):
    if not value_str or not isinstance(value_str, str):
        return None
    
    try:
        match = re.search(r'([\d,.]+)\s*(bps|Kbps|Mbps|Gbps)', value_str, re.IGNORECASE)
        if not match:
            return None
        num_str, unit = match.groups()
        num = float(num_str.replace(',', ''))

        unit = unit.lower()
        if unit == 'bps':
            return num / 1000
        elif unit == 'kbps':
            return num
        elif unit == 'mbps':
            return num * 1000
        elif unit == 'gbps':
            return num * 1000 * 1000
        else:
            return None
    except Exception as e:
        print(f"Error converting value: {value_str} => {e}")
        return None
    
import re

def convert_to_k(value_str):
    if not value_str or not isinstance(value_str, str):
        return None
    
    try:
        match = re.search(r'([\d,.]+)\s*(b|K|M|G)', value_str, re.IGNORECASE)
        if not match:
            return None
        num_str, unit = match.groups()
        num = float(num_str.replace(',', ''))

        unit = unit.lower()
        if unit == 'b':
            return num / 1000
        elif unit == 'k':
            return num
        elif unit == 'm':
            return num * 1000
        elif unit == 'g':
            return num * 1000 * 1000
        else:
            return None
    except Exception as e:
        print(f"Error converting value: {value_str} => {e}")
        return None