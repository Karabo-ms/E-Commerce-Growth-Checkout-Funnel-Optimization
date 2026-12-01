import pandas as pd
import random
from datetime import datetime, timedelta

# Configuration 
num_customers = 255
num_events = 1224
random.seed(42)

cities = ['Johannesburg', 'Cape Town', 'Durban', 'Pretoria', 'Gqeberha', 'Stellenbosch', 'Soweto', 'Mbombela']
gateways = ['Payfast', ' Yoco', 'Peach Payments', 'Ozow']
phone_formats = ['+27{}', '0{}', '27{}']

# 1. Generate Mock Customers
customers_data = []
for c_id in range(1001, 1001 + num_customers):
    base_phone = str(random.randint(600000000, 849999999))
    raw_phone = random.choice(phone_formats).format(base_phone) # Intentionally messy formats
    
    customers_data.append({
        'customer_id': c_id,
        'customer_name': f"Customer_{c_id}",
        'city': random.choices(cities, weights=[35, 25, 15, 10, 5, 4, 4, 2])[0],
        'phone_raw': raw_phone,
        'signup_date': (datetime(2026, 1, 1) + timedelta(days=random.randint(0, 180))).strftime('%Y-%m-%d')
    })

df_customers = pd.DataFrame(customers_data)
df_customers.to_csv('customers.csv', index=False)

# 2. Generate Mock Checkout Funnel Events
funnel_data = []
stages = ['1_cart', '2_checkout', '3_payment_attempted', '4_success']

for e_id in range(50001, 50001 + num_events):
    cust_id = random.randint(1001, 1001 + num_customers - 1)
    created_at = datetime(2026, 6, 1) + timedelta(days=random.randint(0, 120), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    
    # Determine how far the user gets in the funnel
    rand_roll = random.random()
    if rand_roll < 0.30:
        max_stage = 1  # Drops off at cart
    elif rand_roll < 0.55:
        max_stage = 2  # Drops off at checkout entry
    elif rand_roll < 0.70:
        max_stage = 3  # Fails at payment
    else:
        max_stage = 4  # Successful purchase

    session_id = f"SESS_{e_id}"
    order_value = round(random.uniform(150.00, 4500.00), 2) if max_stage >= 2 else 0.00
    
    for stage_idx in range(1, max_stage + 1):
        stage_name = stages[stage_idx - 1]
        
        status_code = 'Completed'
        failure_reason = 'None'
        gateway = 'None'
        
        if stage_name == '3_payment_attempted' and max_stage == 3:
            status_code = 'Failed'
            failure_reason = random.choice(['Insufficient Funds', '3D Secure Abandoned', 'Gateway Timeout', 'Card Declined'])
            gateway = random.choice(gateways)
        elif stage_name == '4_success':
            status_code = 'Success'
            gateway = random.choice(gateways)

        funnel_data.append({
            'event_id': f"EVT_{random.randint(100000, 999999)}",
            'session_id': session_id,
            'customer_id': cust_id,
            'stage': stage_name,
            'order_value_zar': order_value if stage_name != '1_cart' else 0.00,
            'payment_gateway': gateway,
            'status_code': status_code,
            'failure_reason': failure_reason,
            'created_at': created_at.strftime('%Y-%m-%d %H:%M:%S')
        })

df_funnel = pd.DataFrame(funnel_data)
df_funnel.to_csv('checkout_funnel.csv', index=False)

print("Generated 'customers.csv' and 'checkout_funnel.csv' successfully.")