extends RefCounted
## Each woman's own manner, laid over the shared table in fem_bake.gd (whole keys replace the shared ones).
const WIDE := {"stance": 8.5}
const BODY := {
	"tripo_silver": {"fem_idle": {"hip_hand": [-1, 19.0, 10.0, 0.0]},   # upright, composed
		# walk: 100STYLE "Proud", forward walk (The 100STYLE Dataset, Ian Mason, CC BY 4.0), her own hips on top
		"fem_walk": {"src": "sty:Proud_FW", "tempo": 1.18, "stance": 1.8, "arm": [2, 0, -22, 8], "gy": [.9, .8, .8, 1.1, .3, .1], "gr": [3.4, 1.8, .7, 1.6, .2, .1], "sway": 1.2, "arm_gain": .85}},
	"tripo_solia": {      # light on her feet, open shoulders
		"fem_idle": {"pose_r": [-5.0, -1.5, 2.0, 3.5, 0, -3.5], "hip_hand": [-1, 21.0, 15.0, 0.0], "feet": [[12.5, 5.0, 16], [-8.5, -4.0, -12]], "breath": 1.2},
		"fem_walk": {"stance": 4.0, "gr": [.70,.45,.35,.7,.2,.1], "arm_gain": 2.0}, "fem_jog": {"stance": 3.5}, "fem_run": {"stance": 3.5}, "fem_sprint": {"stance": 3.5}},
	"tripo_vicky": {      # a strut: more hip and shoulder; big boots
		"fem_idle": {"feet": [[17.0, 7.0, 16], [-12.0, -4.0, -12]], "shift": [-4.6, 0], "hip_hand": [-1, 25.0, 13.0, 2.0], "pose_r": [-7.5, -2.5, 3, 5, 0, -4]},
		"fem_walk": {"stance": 8.5, "gr": [.95,.55,.35,.9,.2,.1], "gy": [1.1,.7,.6,1.3,.3,.1], "sway": 1.4, "arm": [-3, -13, 4, 10]},
		"fem_jog": {"stance": 8.0, "arm": [-3, -14, 0, 0]}, "fem_run": {"stance": 8.0, "arm": [7, -6, 26, 0]}, "fem_sprint": {"stance": 7.5, "arm": [6, -4, 30, 0]}},
	"tripo_jokerina": {   # playful: head tilt, bigger sway; the same boots
		"fem_idle": {"feet": [[17.0, 7.0, 16], [-12.0, -4.0, -12]], "shift": [-4.8, 0], "hip_hand": [1, 25.0, 13.0, 2.0], "pose_y": [7, 4, 0, -4, -2, -2], "pose_r": [-7.5, -2.5, 3, 5.5, 2, 6], "breath": 1.3},
		"fem_walk": {"stance": 8.5, "gr": [1.0,.6,.4,1.0,.3,.5], "sway": 1.6, "arm": [-3, -13, 6, 14], "arm_gain": 2.1},
		"fem_jog": {"stance": 8.0, "arm": [-3, -14, 0, 0]}, "fem_run": {"stance": 8.0, "arm": [7, -6, 26, 0]}, "fem_sprint": {"stance": 7.5, "arm": [6, -4, 30, 0]}},
	"tripo_cyberagent": { # smooth and quiet: small swing, long line
		"fem_idle": {"pose_r": [-5.5, -1.5, 2.0, 3.5, 0, -1.5], "breath": .8, "hip_hand": [-1, 23.0, 13.0, 2.0]},
		"fem_walk": {"gr": [.70,.4,.3,.6,.15,.05], "arm_gain": 1.4}},
	"tripo_griffena": {   # a predator, but upright: lower chin, arms free
		"fem_idle": {"feet": [[19.0, 8.0, 14], [-15.0, -5.0, -12]], "shift": [-4.0, 0], "hip_hand": [-1, 26.0, 13.0, 2.0], "pose_r": [-5, -1.5, 2, 3.5, 0, -2]},
		"fem_walk": {"stance": 11.0, "pitch": [6, 2, -1, -3, 7, 2], "arm": [-6, -10, 8, 10]},
		"fem_jog": {"stance": 10.5, "arm": [-6, -14, 0, 0]}, "fem_run": {"stance": 10.5, "arm": [5, -6, 26, 0]}, "fem_sprint": {"stance": 10.0, "arm": [4, -4, 30, 0]}},
	"royal_heart": {      # a queen: slow, tall, chin level
		"fem_idle": {"hip_hand": [1, 21.0, 15.0, 1.0], "pose_y": [7, 4, 0, -4, -2, -2], "breath": .8},
		"fem_walk": {"pitch": [4, 0, -4, -6, 4, -1], "arm": [-3, -13, 8, 14]}, "fem_run": {"arm": [6, -6, 26, 0]}, "fem_sprint": {"arm": [5, -4, 30, 0]}, "fem_jog": {"arm": [-4, -14, 0, 0]}}}
