# Energy Bills Comparision

The purpose of this project is to build a tool to compare energy bills for house holds with various distributed energy resources, e.g. solar generation and energy storage devices.

The goal is to simulate the consumption and generation profiles for a set of households with these devices, optimise the consumption of the storage devices so that they minimise the total bill from the tariffs. 


## Billing point
This will be a class with some characteristics that define the point at which an entity is billed for energy. We will need to model consumption profile (e.g. occupancy, insulation), the installed solar generation, installed storage device. From this we will need methods for getting consumption, getting generation, getting optimal schedules for the storage device, and a tariff cost.

### Consumption
This will contain all logic related to the actual consumption profile for a household. It will contain characteristics of the household, including the occupancy, property type, energy performance certificate etc. however as a first instantiation we will just have a simple model for consumption. The purpose of this class is to have two methods: 1) get forecast consumption, 2) get actual consumption. 
When we improve this the following will be useful (https://github.com/OpenSynth-energy/OpenSynth)

### Solar generator
This will need to be a class that abstracts the details of the solar generator. For now we will just keep installed capacity of the array, (more advanced models that include inclination of array, location, and direction will be added later). The purpose of this class is to have two methods: 1) get forecasted generation, 2) get actual generation.

### Storage 
This class contains all logic for the storage device, characteristics are energy capacity and power capacity. We will then implement various methods for scheduling given a forecast of consumption and generation.


## Tariff
This class will implement all logic behind the various energy tarifs a household can choose from, e.g. Octopus 12M Fixed, Flexible Octopus, E.ON Next Flex, Intelligent Octopus Go, Agile Octopus, Octopus Flux. 

