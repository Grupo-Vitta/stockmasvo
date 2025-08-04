from odoo import models, api

class StockQuant(models.Model):
    _inherit = 'stock.quant'

    @api.model
    def create(self, vals):
        res = super().create(vals)
        res._sync_other_locations()
        return res

    def write(self, vals):
        res = super().write(vals)
        self._sync_other_locations()
        return res

    def _sync_other_locations(self):
        sync_locations = [
            'E-Com/Stock',
            'FRAVE/EXISTENCIAS',
            'PROVC/Existencias'
        ]

        for quant in self:
            location_name = quant.location_id.complete_name
            if location_name not in sync_locations:
                continue

            # Recorremos las demás ubicaciones sincronizadas
            for loc in self.env['stock.location'].search([]):
                if loc.complete_name in sync_locations and loc.id != quant.location_id.id:
                    synced_quant = self.env['stock.quant'].search([
                        ('product_id', '=', quant.product_id.id),
                        ('location_id', '=', loc.id)
                    ], limit=1)

                    if synced_quant:
                        synced_quant.quantity = quant.quantity
                    else:
                        self.env['stock.quant'].create({
                            'product_id': quant.product_id.id,
                            'location_id': loc.id,
                            'quantity': quant.quantity,
                            'inventory_quantity': quant.quantity,
                        })
