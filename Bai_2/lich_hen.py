"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""

import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if (
        not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit())
        or int(t[3:]) > 59
        or not "07:00" <= t <= "17:00"
    ):
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        self._items = list(items)
        self._used_codes = set()
        for item in self._items:
            self._used_codes.add(item[1])

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        code = check_code(code)

        if code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {code}")

        time_text = check_time(time_text)

        self._items.append((time_text, code))
        self._used_codes.add(code)

        for i in range(len(self._items) - 1):
            min_index = i
            for j in range(i + 1, len(self._items)):
                if self._items[j][0] < self._items[min_index][0] or (
                    self._items[j][0] == self._items[min_index][0]
                    and self._items[j][1] < self._items[min_index][1]
                ):
                    min_index = j

            if min_index != i:
                self._items[i], self._items[min_index] = (
                    self._items[min_index],
                    self._items[i],
                )

        for i in range(len(self._items)):
            if self._items[i][1] == code:
                return i + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if len(self._items) == 0:
            raise ValueError("Không còn lịch hẹn")

        return self._items.pop(0)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return self._items[:]


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        code = check_code(code)

        if code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {code}")

        time_text = check_time(time_text)
        position = 0

        while position < len(self._items):
            current_time, current_code = self._items[position]
            if time_text < current_time:
                break
            if time_text == current_time and code < current_code:
                break
            position += 1

        self._items.append(None)
        i = len(self._items) - 1

        while i > position:
            self._items[i] = self._items[i - 1]
            i -= 1

        self._items[position] = (time_text, code)
        self._used_codes.add(code)

        return position + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    items = schedule.snapshot()

    if which == "1":
        new_schedule = ScheduleV1(items)

    elif which == "2":
        new_schedule = ScheduleV2(items)

    else:
        raise ValueError("Giải pháp phải là 1 hoặc 2")

    for code in schedule._used_codes:
        new_schedule._used_codes.add(code)

    return new_schedule


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (
        ("VM1001", "08:30"),
        ("VM1002", "07:45"),
        ("VM1003", "10:15"),
        ("VM1004", "08:30"),
    ):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rng = random.Random(7)
    all_orders = []

    max_size = max(sizes, default=0)

    for i in range(max_size):
        total_minutes = rng.randint(7 * 60, 17 * 60)

        hour = total_minutes // 60
        minute = total_minutes % 60

        code = f"VM{i:04d}"
        time_text = f"{hour:02d}:{minute:02d}"

        all_orders.append((code, time_text))

    results = []

    for size in sizes:
        orders = all_orders[:size]

        def run_v1():
            schedule = ScheduleV1()
            for code, time_text in orders:
                schedule.add(code, time_text)

        time_v1 = timeit.timeit(run_v1, number=1) * 1000

        def run_v2():
            schedule = ScheduleV2()
            for code, time_text in orders:
                schedule.add(code, time_text)

        time_v2 = timeit.timeit(run_v2, number=1) * 1000
        results.append((size, time_v1, time_v2))

    return results
