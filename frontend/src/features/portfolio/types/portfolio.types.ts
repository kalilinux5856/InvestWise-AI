export interface Holding {
    symbol: string;
    name?: string;
    quantity: number;
    average_price: number;
    current_price?: number;
    market_value?: number;
    invested_value?: number;
    return_value?: number;
    return_percentage?: number;
  }

  export interface Portfolio {
    id?: string;
    user_id?: string;
    name?: string;
    total_value?: number;
    invested_value?: number;
    total_return?: number;
    total_return_percentage?: number;
    holdings: Holding[];
  }