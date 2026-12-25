import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from etl_pandas import transform

def test_cleaning_and_calculated_amounts():
    raw = pd.DataFrame({
        "Order ID":["A1","A2","A2","A3"],
        "Order Date":["2025-01-01","2025-01-02","2025-01-02","bad-date"],
        "Customer ID":["C1","C2","C2","C3"], "Customer Name":["Ana",None,None,"X"],
        "Product ID":["P1","P2","P2","P3"], "Product Name":["Phone","Mouse","Mouse","Desk"],
        "Category":["Tech","Accessory","Accessory","Furniture"], "Region":[" rabat ",None,None,"Casa"],
        "Quantity":[2,1,1,3], "Unit Price":[100,50,50,20], "Discount":[.1,None,None,0],
        "Payment Method":["Card","Cash","Cash","Card"]})
    result = transform(raw)
    assert list(result.order_id) == ["A1", "A2"]
    assert result.iloc[0].net_amount == 180
    assert result.iloc[0].region == "Rabat"
    assert result.iloc[1].net_amount == 50
    assert result.iloc[1].region == "Unknown"

def test_invalid_quantity_removed():
    raw = pd.DataFrame({"Order ID":["A"],"Order Date":["2025-01-01"],"Customer ID":["C"],"Customer Name":["N"],"Product ID":["P"],"Product Name":["X"],"Category":["Y"],"Region":["R"],"Quantity":[0],"Unit Price":[10],"Discount":[0],"Payment Method":["Card"]})
    assert transform(raw).empty


def test_product_name_keeps_acronyms():
    raw = pd.DataFrame({"Order ID":["A"],"Order Date":["2025-01-01"],"Customer ID":["C"],"Customer Name":["N"],"Product ID":["P"],"Product Name":[" USB-C Hub "],"Category":["Y"],"Region":["R"],"Quantity":[1],"Unit Price":[10],"Discount":[0],"Payment Method":["Card"]})
    assert transform(raw).iloc[0].product_name == "USB-C Hub"
