from decimal import Decimal
from typing import Dict

class InterestRateEngine:
    """
    Motor Financiero Algorítmico de BlackRock Habbo.
    Implementa un modelo de 'Curva Quebrada' (Kinked Rate Model) similar a Aave/Compound.
    """
    
    def __init__(self):
        # Parámetros del modelo (Valores sugeridos para un entorno bancario de Habbo)
        self.base_rate = Decimal("0.02")  # 2% Tasa base
        self.u_optimal = Decimal("0.80")  # 80% Utilización óptima
        self.slope_1 = Decimal("0.04")    # 4% Crecimiento suave hasta el punto óptimo
        self.slope_2 = Decimal("0.75")    # 75% Salto agresivo si falta liquidez (Slope 2)

    def calculate_rates(self, total_liquidity: Decimal, total_borrowed: Decimal) -> Dict[str, Decimal]:
        """
        Calcula la tasa de préstamo (Borrow Rate) basada en la utilización actual.
        """
        if total_liquidity == 0:
            return {"utilization": Decimal("0"), "borrow_rate": self.base_rate + self.slope_2}

        # U = Total Prestado / Liquidez Total
        utilization = total_borrowed / total_liquidity

        if utilization <= self.u_optimal:
            # Tramo 1: Crecimiento suave
            # Rate = Base + (U / U_opt) * Slope 1
            borrow_rate = self.base_rate + (utilization / self.u_optimal) * self.slope_1
        else:
            # Tramo 2: Penalización por escasez
            # Rate = Base + Slope 1 + ((U - U_opt) / (1 - U_opt)) * Slope 2
            ratio_above_optimal = (utilization - self.u_optimal) / (Decimal("1") - self.u_optimal)
            borrow_rate = self.base_rate + self.slope_1 + (ratio_above_optimal * self.slope_2)

        # La tasa de depósito (Supply Rate) suele ser una fracción de la de préstamo ajustada por utilización
        supply_rate = borrow_rate * utilization * Decimal("0.90") # 10% de reserva para el banco

        return {
            "utilization": utilization.quantize(Decimal("0.0001")),
            "borrow_rate": borrow_rate.quantize(Decimal("0.0001")),
            "supply_rate": supply_rate.quantize(Decimal("0.0001"))
        }

# Instancia global del motor
blackrock_engine = InterestRateEngine()
