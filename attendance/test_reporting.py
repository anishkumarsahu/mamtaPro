import unittest
from datetime import date, time
from types import SimpleNamespace

from attendance.reporting import build_report_months


def record(day, employee=1, login=None, logout=None, status='Present', deleted=False):
    return SimpleNamespace(employeeID_id=employee, attendanceDate=day,
                           loginTime=login, logoutTime=logout,
                           attendanceStatus=status, isDeleted=deleted)


class AttendanceReportTests(unittest.TestCase):
    def setUp(self):
        self.employees = [SimpleNamespace(pk=1, name='Anil'), SimpleNamespace(pk=2, name='Beigo')]

    def test_separate_months_and_aligned_totals(self):
        for year, expected in [(2024, [31, 29, 31]), (2026, [31, 28, 31])]:
            months = build_report_months(self.employees, [], date(year, 1, 1), date(year, 3, 31))
            self.assertEqual([len(m['days']) for m in months], expected)
            for month in months:
                self.assertEqual(len(month['rows']), 2)
                for row in month['rows']:
                    self.assertEqual(len(row['attendance']), len(month['days']))
                    self.assertEqual(sum(row[k] for k in ('P', 'HD', 'A', 'H', 'NR')), len(month['days']))

    def test_sunday_priority_and_no_group_attendance(self):
        records = [record(date(2026, 10, 1)), record(date(2026, 10, 2), login=time(9), logout=time(17)),
                   record(date(2026, 10, 3), status='Absent'),
                   record(date(2026, 10, 4), login=time(9), logout=time(17)),
                   record(date(2026, 10, 5), login=time(9)),
                   record(date(2026, 10, 6), login=time(9), deleted=True)]
        rows = build_report_months(self.employees, records, date(2026, 10, 1), date(2026, 10, 31))[0]['rows']
        self.assertEqual(rows[0]['attendance'][:6], ['NR', 'P', 'A', 'P', 'HD', 'NR'])
        self.assertEqual(rows[1]['attendance'][:6], ['NR', 'A', 'A', 'H', 'A', 'NR'])
        self.assertEqual(rows[0]['attendance'][10], 'H')  # Sunday with no records at all.

    def test_single_employee_uses_full_group_and_half_day_boundary(self):
        records = [record(date(2026, 10, 1), employee=2, login=time(9)),
                   record(date(2026, 10, 2), login=time(9), logout=time(15, 59)),
                   record(date(2026, 10, 3), login=time(9), logout=time(16))]
        row = build_report_months(self.employees[:1], records, date(2026, 10, 1), date(2026, 10, 31))[0]['rows'][0]
        self.assertEqual(row['attendance'][:3], ['A', 'HD', 'P'])

    def test_reversed_dates_across_year(self):
        months = build_report_months(self.employees, [], date(2027, 1, 3), date(2026, 12, 30))
        self.assertEqual([m['label'] for m in months], ['December 2026', 'January 2027'])


if __name__ == '__main__':
    unittest.main()
