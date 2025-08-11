import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point
import contextily as ctx

# Synthetic Data - Replace with real data sources
# 1. Demographic Data (Population Density, Income)
demographics_data = {
    'Location_ID': [1, 2, 3, 4, 5],
    'Latitude': [34.0522, 34.0600, 34.0700, 34.0400, 34.0550],
    'Longitude': [-118.2437, -118.2500, -118.2600, -118.2300, -118.2400],
    'Population_Density': [5000, 6000, 4500, 7000, 5500],
    'Median_Income': [60000, 70000, 55000, 80000, 65000]
}
demographics_df = pd.DataFrame(demographics_data)

# 2. Competitor Locations
competitor_data = {
    'Competitor_ID': [1, 2, 3],
    'Latitude': [34.0510, 34.0650, 34.0450],
    'Longitude': [-118.2450, -118.2550, -118.2350]
}
competitor_df = pd.DataFrame(competitor_data)

# 3. Foot Traffic Data (Simulated)
foot_traffic_data = {
    'Location_ID': [1, 2, 3, 4, 5],
    'Foot_Traffic': [300, 400, 250, 500, 350]
}
foot_traffic_df = pd.DataFrame(foot_traffic_data)

# Geospatial Analysis
# Create GeoDataFrames
demographics_gdf = gpd.GeoDataFrame(
    demographics_df, geometry=[Point(xy) for xy in zip(demographics_df.Longitude, demographics_df.Latitude)], crs="EPSG:4326")
competitor_gdf = gpd.GeoDataFrame(
    competitor_df, geometry=[Point(xy) for xy in zip(competitor_df.Longitude, competitor_df.Latitude)], crs="EPSG:4326")

# Project to a local CRS for distance calculations (e.g., UTM zone)
demographics_gdf = demographics_gdf.to_crs(epsg=32611)
competitor_gdf = competitor_gdf.to_crs(epsg=32611)

# Calculate distance to nearest competitor
def nearest_neighbor(row, competitor_gdf):
    geom = row['geometry']
    nearest = competitor_gdf.distance(geom).min()
    return nearest

demographics_gdf['Distance_to_Competitor'] = demographics_gdf.apply(lambda row: nearest_neighbor(row, competitor_gdf), axis=1)

# Merge Foot Traffic Data
demographics_gdf = demographics_gdf.merge(foot_traffic_df, on='Location_ID')

# Scoring (Simple Example - Refine based on domain knowledge)
demographics_gdf['Score'] = (
    demographics_gdf['Population_Density'] * 0.4 +
    demographics_gdf['Median_Income'] * 0.3 +
    demographics_gdf['Foot_Traffic'] * 0.2 -
    demographics_gdf['Distance_to_Competitor'] * 0.1
)

# Identify Best Location
best_location = demographics_gdf.loc[demographics_gdf['Score'].idxmax()]
print("Best Location:")
print(best_location)

# Visualization (Basic Map)
ax = demographics_gdf.plot(column='Score', legend=True, figsize=(10, 8), cmap='viridis')
competitor_gdf.plot(ax=ax, marker='x', color='red', markersize=50, label='Competitors')
plt.plot(best_location['geometry'].x, best_location['geometry'].y, marker='o', color='blue', markersize=10, label='Optimal Location')

ctx.add_basemap(ax, crs=demographics_gdf.crs)

plt.title('Dessert Restaurant Location Analysis')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.legend()
plt.show()