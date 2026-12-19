"""Precompute a sensitivity example on desktop. The phone never runs scientific Python."""
from aquacrop import AquaCropModel, Soil, Crop, InitialWaterContent
from aquacrop.utils import prepare_weather, get_filepath
import nashpy, numpy as np, json
from pathlib import Path
weather=prepare_weather(get_filepath('tunis_climate.txt'))
print(weather.iloc[[0,-1]])
def simulate(rain):
    df=weather.copy()
    df['Precipitation']*=rain
    m=AquaCropModel(sim_start_time='1979/10/01',sim_end_time='1985/05/30',weather_df=df,
        soil=Soil(soil_type='SandyLoam'),crop=Crop('Wheat',planting_date='10/01'),
        initial_water_content=InitialWaterContent(value=['FC']))
    m.run_model(till_termination=True)
    stats=m.get_simulation_results()
    print(stats.columns)
    y=stats['Dry yield (tonne/ha)'].values
    return list(y.round(3))
# Both countries can share or hoard. Payoffs are illustrative, in utility points.
def game(bonus):
    a=np.array([[3+bonus,0],[5,1]])
    return [[x.tolist(),y.tolist()] for x,y in nashpy.Game(a,a.T).support_enumeration()]
v=dict(wheat=[simulate(1),simulate(.55)],cooperation=[game(0),game(3)])
print(v)
Path('evidence/scenarios.json').write_text(json.dumps(v,indent=1)+'\n')
