import time
import functools


def cache(func):
    """
    Oddiy kesh dekoratori.
    Bir xil argumentlar bilan chaqirilsa, qayta hisoblash o'rniga
    saqlangan natijani qaytaradi.
    """
    storage = {}

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = (args, tuple(sorted(kwargs.items())))
        if key in storage:
            print(f"  [kesh] '{func.__name__}({args})' — saqlangandan olindi")
            return storage[key]
        result = func(*args, **kwargs)
        storage[key] = result
        print(f"  [hisob] '{func.__name__}({args})' — hisoblandi va saqlandi")
        return result

    wrapper.cache_info = lambda: storage
    wrapper.cache_clear = lambda: storage.clear()
    return wrapper


def timer(func):
    """Funksiya necha sekund ishlashini o'lchaydi."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  [vaqt] '{func.__name__}' — {elapsed:.6f} sekund")
        return result
    return wrapper


def retry(times=3, exceptions=(Exception,)):
    """
    Xato chiqsa, funksiyani qayta urinib ko'radi.
    times  — necha marta urinish
    exceptions — qaysi xatolarni ushlash
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    print(f"  [retry] {attempt}-urinish xato: {e}")
                    if attempt == times:
                        raise
        return wrapper
    return decorator


def validate_types(**expected_types):
    """
    Funksiya argumentlari turini tekshiradi.
    Ishlatilishi: @validate_types(x=int, y=float)
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for param, expected in expected_types.items():
                if param in kwargs:
                    val = kwargs[param]
                    if not isinstance(val, expected):
                        raise TypeError(
                            f"'{param}' {expected.__name__} bo'lishi kerak, "
                            f"lekin {type(val).__name__} keldi."
                        )
            return func(*args, **kwargs)
        return wrapper
    return decorator


# ── Dekoratorlarni qo'llaymiz ──────────────────────────────────────

@cache
@timer
def fibonacci(n: int) -> int:
    """n-Fibonacci sonini rekursiv hisoblaydi."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@retry(times=3, exceptions=(ValueError,))
def parse_int(value: str) -> int:
    """Satrni butun songa aylantiradi; muvaffaqiyatsiz bo'lsa qayta urinadi."""
    result = int(value)
    return result


@validate_types(x=int, y=int)
def multiply(x: int, y: int) -> int:
    return x * y


# ── TEST ────────────────────────────────────────────────────────────
if __name__ == "__main__":

    print("=" * 45)
    print("1) Kesh dekoratori — Fibonacci")
    print("=" * 45)
    print(fibonacci(10))   # hisoblandi
    print(fibonacci(10))   # keshdan olindi
    print(fibonacci(6))    # keshdan olindi (oraliq qiymat)

    print("\nKesh holati:", fibonacci.cache_info())
    fibonacci.cache_clear()
    print("Kesh tozalandi:", fibonacci.cache_info())

    print("\n" + "=" * 45)
    print("2) Retry dekoratori")
    print("=" * 45)
    try:
        parse_int("salom")   # 3 marta urinadi, so'ng xato chiqaradi
    except ValueError:
        print("  3 urinishdan keyin ham muvaffaqiyatsiz.")

    print(parse_int("42"))   # muvaffaqiyatli

    print("\n" + "=" * 45)
    print("3) Tur tekshiruv dekoratori")
    print("=" * 45)
    print(multiply(x=6, y=7))
    try:
        multiply(x="6", y=7)
    except TypeError as e:
        print(f"  Xato: {e}")
