"""Calendar and status rules shared by both attendance PDF reports."""
import calendar
from collections import Counter
from datetime import date


def build_report_months(employees, records, start_date, end_date):
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    # Records cover the whole employee group, even for a single-person report.
    attendance = {}
    recorded_dates = set()
    for record in records:
        if record.isDeleted or not record.attendanceDate:
            continue
        attendance[(record.employeeID_id, record.attendanceDate)] = record
        if (record.loginTime is not None or record.logoutTime is not None or
                (record.attendanceStatus or '').lower() == 'absent'):
            recorded_dates.add(record.attendanceDate)

    months = []
    month = start_date.replace(day=1)
    while month <= end_date:
        days = [date(month.year, month.month, day) for day in
                range(1, calendar.monthrange(month.year, month.month)[1] + 1)]
        rows = []
        for employee in employees:
            statuses = []
            for day in days:
                record = attendance.get((employee.pk, day))
                login = record.loginTime if record else None
                logout = record.logoutTime if record else None
                if day.weekday() == 6 and login is None:
                    status = 'H'
                elif day not in recorded_dates:
                    status = 'NR'
                elif login is None and logout is None:
                    status = 'A'
                elif logout is None or logout.hour < 16:
                    status = 'HD'
                else:
                    status = 'P'
                statuses.append(status)
            counts = Counter(statuses)
            rows.append(dict(Name=employee.name, attendance=statuses,
                             **{key: counts[key] for key in ('P', 'HD', 'A', 'H', 'NR')}))
        months.append({'label': month.strftime('%B %Y'), 'days': days, 'rows': rows})
        month = date(month.year + (month.month == 12), month.month % 12 + 1, 1)
    return months
