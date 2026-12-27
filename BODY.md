# The village

A seeded hourly clock drives light, weather, sounds and two villagers rotating between four landmarks every four hours. Alice starts in the northwest room facing east. Garden, library and workshop occupy the other corners. Five lanes connect them. There are no walls or hazards beyond the edge of this 3×3 grid.

The observer exposes her tile and a forward 90-degree cone with Manhattan range two, reduced to one at night or in rain. Nearby voices carry one tile. Touch identifies objects on her tile. Position, orientation, energy and inventory are proprioception. In the ASCII view arrows mark Alice, @ a visible villager and ? unknown space. Lowercase initials mark places. JSON includes sensory details. The map holds last sightings, which can go stale.

Walking costs two energy, clockwise turning and picking up cost one. Rest restores five up to 16. Blocked or empty actions cost energy when available and record failure. Sleep restores full energy. Autonomous decisions use sensed tiles, heard voices, drive priorities and remembered routes. Navigation is a local heuristic. There is no global path planner. The mind records smoothed feelings by place and preferences by cue and speaker. Trust rises more slowly than it falls. Openness changes by up to .005 per experience within [.2,.8]. Sleep recombines two salient recent memories and reduces day-old polarity by five percent per sleep.

The observer is the village information boundary. Caregiver statements are unverified reports. The simulation save contains hidden physical state for restart. Never pass that save to speech generation.
