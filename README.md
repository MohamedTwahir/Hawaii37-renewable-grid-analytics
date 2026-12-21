# **Machine Learning-Based Assessment of Voltage and Transmission Congestion Risks Under Increasing Renewable Energy Penetration: A Case Study of the Texas A&M Synthetic Hawaii 37-Bus Power System.**
**Project status:** In Progress

**Research focus:** Power System Analysis | Renewable Energy Integration | Grid Stability | Machine Learning
## The project  initially investigates:
1. Bus voltage profile and voltage deviations.
2. Generation and demand distribution.
3. Reactive-power characteristics.
4. Identification of buses that may be vulnerable to voltage problems.
Later, we can investigate renewable integration scenarios by modifying generation and demand in PowerWorld and observing the resulting network response.
 data cleaning and validation
## I will be starting with the following analysis before introducing machine learning to the project.
    1. Generation analysis -  identify generator buses and respective active and reactive power contributions.
    2. Load analysis - calculating total demand and identify largest load buses.
    3. Voltage analysis - inspect voltage magnitudes, identify weakest voltage buses and check voltage deviations.
    4. Reactive power analysis - inspect reactive power and switched shunt compensation.


## Current objective:
Investigate how increasing renewable energy affects:
1. Bus voltage profiles.
2. Transmission line and transformer loading.
3. Active and reactive power losses.
4. potential transmission congestion.
5. The ability of the network to accomodate higher renewable penetration.

Baseline = existing operating conditions on the power world case.
Scenario 1 = 10% integration.
Scenario 2 = 20% integration.
Scenario 3 = 30% integration.
Scenario 4 = 40% integration.

## WORKFLOW
1. Generator technology identification
   
   Identify existing generation types, ratings, operating limits and dispatch.
2. Renewable integration planning
   
   Select candidate connection buses and renewable technologies, initially solar PV.
3. Scenario development
   
   Develop controlled renewable penetration levels.
4. PowerWorld simulations
   
   Modify generator dispatch and run load-flow simulations for each scenario.
5. Python analysis
   
   Compare voltage, branch loading, losses and other performance indicators.
6. Research interpretation
   
   Identify network limitations and assess renewable hosting capability.
7. Machine learning
   
   Once we have sufficient scenario data, investigate prediction of voltage and congestion risks.