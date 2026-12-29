from geopy.distance import geodesic

reading = (51.4545, -0.9781)
london = (51.5072, -0.1276)

distance = geodesic(reading, london).miles

print(f"Reading to London: {distance:.2f} miles")