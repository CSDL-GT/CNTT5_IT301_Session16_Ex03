"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned = str(text).strip()
    err_msg = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError(err_msg)
    hh_str, mm_str = cleaned[:2], cleaned[3:]
    if not (hh_str.isdigit() and mm_str.isdigit()):
        raise ValueError(err_msg)
    hh, mm = int(hh_str), int(mm_str)
    if not (8 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError(err_msg)
    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    target = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == target:
            return show
    raise ValueError(f"Không có suất {target}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    norm_code = str(code).strip().upper()
    if not norm_code:
        raise ValueError(f"Mã suất trống hoặc đã có: {norm_code}")
    for show in shows:
        if show[0].upper() == norm_code:
            raise ValueError(f"Mã suất trống hoặc đã có: {norm_code}")

    norm_film = str(film).strip()
    if not norm_film:
        raise ValueError("Tên phim không được để trống")

    norm_time = check_time(time_text)

    raw_seats = str(seats_text).strip()
    if not raw_seats.isdigit():
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    seats = int(raw_seats)
    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([norm_code, norm_film, norm_time, seats])
    return norm_code


def _comes_before(show_a, show_b, mode):
    """True nếu suất a đứng trước suất b theo mode ("gio" hoặc "ghe"); cùng khóa thì theo mã."""
    if mode == "gio":
        if show_a[2] != show_b[2]:
            return show_a[2] < show_b[2]
        return show_a[0].upper() < show_b[0].upper()
    if mode == "ghe":
        if show_a[3] != show_b[3]:
            return show_a[3] > show_b[3]
        return show_a[0].upper() < show_b[0].upper()
    raise ValueError("Chế độ xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ xếp không hợp lệ")
    # Tạo bản chép nông từng suất để không làm thay đổi lịch gốc
    result = [list(show) for show in shows]
    n = len(result)
    if n <= 1:
        return result, 0

    passes = 0
    for i in range(n - 1):
        swapped = False
        passes += 1
        for j in range(n - 1 - i):
            # Nếu result[j+1] cần đứng trước result[j] thì đổi chỗ
            if _comes_before(result[j + 1], result[j], mode):
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    raw_qty = str(qty_text).strip()
    if not raw_qty.isdigit():
        raise ValueError("Số vé phải từ 1 đến 10")
    qty = int(raw_qty)
    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")
    if show[3] < qty:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    show[3] -= qty
    return show[3]