# -*- coding: utf-8 -*-

from odoo import fields, models


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    assignment_status = fields.Selection([
        ('pending', 'Pending'),
        ('given', 'Given'),
        ('returned', 'Returned'),
    ], string='Assignment Status', default='pending', tracking=True,
       help="Track the assignment status of equipment to an employee")
