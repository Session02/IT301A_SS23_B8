def total(prices):
    # Có sẵn. Tổng giá trị đơn hàng.
    return sum(prices)


def ai_cheapest(prices, k):
    # Có sẵn. Mã do trợ lý AI viết: k giá thấp nhất. KHÔNG sửa hàm này.
    prices.sort()
    return prices[:k]


def ai_merge(day_orders, night_orders):
    # Có sẵn. Mã do trợ lý AI viết: gộp đơn ca ngày và ca đêm. KHÔNG sửa hàm này.
    for order in night_orders:
        day_orders.append(order)
    return day_orders


def ai_restock(stock, code, quantity):
    # Có sẵn. Mã do trợ lý AI viết: tồn kho mới sau khi nhập thêm. KHÔNG sửa hàm này.
    stock[code] = stock.get(code, 0) + quantity
    return stock


def ai_first(prices):
    # Có sẵn. Mã do trợ lý AI viết: giá đầu tiên của danh sách. KHÔNG sửa hàm này.
    return prices[0]


def snapshot(value):
    # Bản chụp một tham số: list và dict chụp bằng bản sao, kiểu khác giữ nguyên.
    if isinstance(value, list):
        return list(value)
    if isinstance(value, dict):
        return dict(value)
    return value


def check_input(func, args):
    # Gọi func(*args) rồi báo tham số đầu tiên bị sửa (đếm từ 1), hoặc "giữ nguyên dữ liệu".
    before = [snapshot(arg) for arg in args]       # chụp TỪNG tham số (không phải list(args))
    note = ""
    try:
        func(*args)
    except Exception as error:                     # hàm báo lỗi vẫn phải kiểm tra dữ liệu
        note = f" (hàm báo {type(error).__name__})"
    for position, (old, new) in enumerate(zip(before, args), start=1):
        if old != new:
            return f"sửa tham số thứ {position}: {old} → {new}{note}"
    return "giữ nguyên dữ liệu" + note             # chỉ trả sau khi xét HẾT mọi tham số


if __name__ == "__main__":
    print("total      :", check_input(total, ([30, 10, 20],)))
    print("ai_cheapest:", check_input(ai_cheapest, ([30, 10, 20], 2)))
    print("ai_merge   :", check_input(ai_merge, ([101, 102], [201])))
    print("ai_merge   :", check_input(ai_merge, ([101, 102], [])))
    print("ai_restock :", check_input(ai_restock, ({"SP01": 5}, "SP02", 3)))
    print("ai_first   :", check_input(ai_first, ([],)))
