"""Quick test script to check AsterDEX API responses"""
import requests
import json

print("Testing AsterDEX Futures API...")
print("="*50)

# Test 1: Get contracts
print("\n1. Testing /fapi/v1/contracts")
try:
    response = requests.get("https://fapi.asterdex.com/fapi/v1/contracts", timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response type: {type(data)}")
        if isinstance(data, list) and len(data) > 0:
            print(f"Total contracts: {len(data)}")
            print(f"First 3 contracts:")
            for i, contract in enumerate(data[:3]):
                print(f"  {i+1}. {json.dumps(contract, indent=4)}")
        else:
            print(f"Data: {json.dumps(data, indent=2)}")
except Exception as e:
    print(f"Error: {e}")

# Test 2: Get ticker prices
print("\n2. Testing /fapi/v1/ticker/price")
try:
    response = requests.get("https://fapi.asterdex.com/fapi/v1/ticker/price", timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response type: {type(data)}")
        if isinstance(data, list) and len(data) > 0:
            print(f"Total tickers: {len(data)}")
            print(f"First 5 tickers:")
            for i, ticker in enumerate(data[:5]):
                print(f"  {i+1}. {json.dumps(ticker, indent=4)}")
        else:
            print(f"Data: {json.dumps(data, indent=2)}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: Get ticker/24hr (если есть)
print("\n3. Testing /fapi/v1/ticker/24hr")
try:
    response = requests.get("https://fapi.asterdex.com/fapi/v1/ticker/24hr", timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response type: {type(data)}")
        if isinstance(data, list) and len(data) > 0:
            print(f"Total tickers: {len(data)}")
            print(f"First 3 tickers:")
            for i, ticker in enumerate(data[:3]):
                print(f"  {i+1}. {json.dumps(ticker, indent=4)}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*50)
print("Test complete!")
