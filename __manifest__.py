# -*- coding: utf-8 -*-

{
    'name': 'Employee Equipment Enhancement',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Add Equipment tab to Employee form with assignment status tracking',
    'description': """
Employee Equipment Enhancement
==============================
This module enhances the employee form by adding an Equipment tab that displays 
all maintenance equipment assigned to the employee.

Features:
- Equipment tab in employee form view
- Assignment status field (Pending, Given, Returned)
- Access rights for viewing and managing equipment assignments
- **Automatic Return Processing**: When inventory returns are validated, 
  equipment is automatically marked as 'Returned', cleared from employee, 
  and archived for history
""",
    'author': 'eyosias yitay',
    'website': '',
    'depends': ['hr_maintenance', 'stock'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/maintenance_equipment_views.xml',
        'views/hr_employee_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
