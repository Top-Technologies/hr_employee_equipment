# -*- coding: utf-8 -*-

import logging
from odoo import models

_logger = logging.getLogger(__name__)


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def button_validate(self):
        """Override to handle equipment assignment on deliveries and returns."""
        res = super().button_validate()
        
        # Process equipment for validated pickings
        for picking in self:
            if picking.state == 'done':
                picking._process_equipment_assignment()
        
        return res

    def _process_equipment_assignment(self):
        """Handle equipment creation on delivery and archival on return."""
        self.ensure_one()
        
        # Get employee from delivery address (partner_id)
        partner = self.partner_id
        if not partner:
            return
        
        # Find employee linked to this partner
        employee = self.env['hr.employee'].search([
            '|', '|',
            ('work_contact_id', '=', partner.id),
            ('user_id.partner_id', '=', partner.id),
            ('address_id', '=', partner.id)
        ], limit=1)
        
        # Also try to find by partner name matching employee name
        if not employee:
            employee = self.env['hr.employee'].search([
                ('name', '=ilike', partner.name)
            ], limit=1)
        
        if not employee:
            _logger.info("Equipment: No employee found for partner %s", partner.name)
            return
        
        _logger.info("Equipment: Processing picking %s for employee %s", 
                     self.name, employee.name)
        
        if self.picking_type_code == 'outgoing':
            self._create_equipment_on_delivery(employee)
        elif self.picking_type_code == 'incoming':
            self._archive_equipment_on_return(employee)

    def _create_equipment_on_delivery(self, employee):
        """Create maintenance equipment for each product delivered to employee."""
        Equipment = self.env['maintenance.equipment']
        created_count = 0
        
        for move in self.move_ids.filtered(lambda m: m.state == 'done'):
            product = move.product_id
            
            # Handle serialized products (each serial = one equipment)
            if move.lot_ids:
                for lot in move.lot_ids:
                    existing = Equipment.with_context(active_test=False).search([
                        ('serial_no', '=', lot.name)
                    ], limit=1)
                    
                    if existing:
                        existing.write({
                            'active': True,
                            'employee_id': employee.id,
                            'equipment_assign_to': 'employee',
                            'assignment_status': 'given',
                        })
                    else:
                        Equipment.create({
                            'name': product.name,
                            'serial_no': lot.name,
                            'employee_id': employee.id,
                            'equipment_assign_to': 'employee',
                            'assignment_status': 'given',
                        })
                    created_count += 1
            else:
                # Non-serialized: create one equipment per quantity
                qty = int(move.quantity)
                for i in range(qty):
                    Equipment.create({
                        'name': product.name,
                        'employee_id': employee.id,
                        'equipment_assign_to': 'employee',
                        'assignment_status': 'given',
                    })
                    created_count += 1
        
        _logger.info("Equipment: Created %d equipment for employee %s", 
                     created_count, employee.name)

    def _archive_equipment_on_return(self, employee):
        """Archive equipment when employee returns materials.
        
        Only archive the EXACT quantity returned, not all equipment.
        """
        # Build a dict of product_name -> quantity to return
        return_quantities = {}
        return_serials = set()
        
        for move in self.move_ids.filtered(lambda m: m.state == 'done'):
            product_name = move.product_id.name
            
            if move.lot_ids:
                # Serialized: track by serial number
                for lot in move.lot_ids:
                    return_serials.add(lot.name)
            else:
                # Non-serialized: track by quantity
                return_quantities[product_name] = return_quantities.get(product_name, 0) + int(move.quantity)
        
        # Get all equipment assigned to this employee
        equipment_to_check = self.env['maintenance.equipment'].search([
            ('employee_id', '=', employee.id),
            ('assignment_status', 'in', ['pending', 'given'])
        ])
        
        archived_count = 0
        
        for equip in equipment_to_check:
            should_archive = False
            
            # Match by serial number first - these are exact matches
            if equip.serial_no and equip.serial_no in return_serials:
                should_archive = True
                return_serials.discard(equip.serial_no)
            
            # For non-serialized, match by product name and respect quantity
            elif not equip.serial_no and equip.name in return_quantities:
                if return_quantities[equip.name] > 0:
                    should_archive = True
                    return_quantities[equip.name] -= 1
            
            if should_archive:
                equip.write({
                    'assignment_status': 'returned',
                    'employee_id': False,
                    'active': False,
                })
                archived_count += 1
        
        _logger.info("Equipment: Archived %d equipment from employee %s", 
                     archived_count, employee.name)



