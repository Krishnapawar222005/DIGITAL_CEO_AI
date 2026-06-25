def calculate_roi(investment: float, return_val: float) -> dict:
    """Calculates ROI (Return on Investment) and Net Profit."""
    try:
        investment = float(investment)
        return_val = float(return_val)
        if investment <= 0:
            return {"error": "Investment must be greater than 0"}
            
        net_profit = return_val - investment
        roi_percentage = (net_profit / investment) * 100
        
        return {
            "investment": investment,
            "return_value": return_val,
            "net_profit": round(net_profit, 2),
            "roi_percentage": round(roi_percentage, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def calculate_break_even(fixed_costs: float, selling_price: float, variable_cost: float) -> dict:
    """Calculates the break-even volume (units) and revenue."""
    try:
        fixed_costs = float(fixed_costs)
        selling_price = float(selling_price)
        variable_cost = float(variable_cost)
        
        if selling_price <= variable_cost:
            return {"error": "Selling price must be greater than variable cost per unit to achieve break-even"}
            
        contribution_margin = selling_price - variable_cost
        break_even_units = fixed_costs / contribution_margin
        break_even_revenue = break_even_units * selling_price
        
        return {
            "fixed_costs": fixed_costs,
            "selling_price": selling_price,
            "variable_cost": variable_cost,
            "contribution_margin": round(contribution_margin, 2),
            "break_even_units": round(break_even_units, 2),
            "break_even_revenue": round(break_even_revenue, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def project_revenue(initial_rev: float, growth_rate: float, years: int) -> dict:
    """Generates revenue projections over a series of years based on compound annual growth rate."""
    try:
        initial_rev = float(initial_rev)
        growth_rate = float(growth_rate)
        years = int(years)
        
        if initial_rev < 0:
            return {"error": "Initial revenue cannot be negative"}
        if years <= 0 or years > 20:
            return {"error": "Years must be between 1 and 20"}
            
        projections = []
        current_rev = initial_rev
        for y in range(1, years + 1):
            current_rev = current_rev * (1 + growth_rate)
            projections.append({
                "year": y,
                "revenue": round(current_rev, 2)
            })
            
        return {
            "initial_revenue": initial_rev,
            "growth_rate_percentage": round(growth_rate * 100, 2),
            "projections": projections
        }
    except Exception as e:
        return {"error": str(e)}
