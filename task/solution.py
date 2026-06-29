_VALUES = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
           (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]

def to_roman(n):
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 3999:
        raise ValueError("out of range")
    out = []
    for v, sym in _VALUES:
        while n >= v:
            out.append(sym); n -= v
    return "".join(out)

def from_roman(s):
    if not isinstance(s, str) or not s:
        raise ValueError("empty")
    i = total = 0
    for v, sym in _VALUES:
        while s[i:i+len(sym)] == sym:
            total += v; i += len(sym)
    if i != len(s) or to_roman(total) != s:
        raise ValueError("malformed")
    return total
