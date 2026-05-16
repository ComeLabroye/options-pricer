class Option:
    def __init__(self, underlying, strike, maturity, option_type, nature):
        self.underlying = underlying
        self.strike = strike
        self.maturity = maturity
        self.option_type = option_type #'call' ou 'put'
        self.nature = nature #'european' ou 'american'