# Branched hair in Blender

Use this when the drawing shows a lock dividing partway down its length, a twist exposing the underside, or bangs forking into unequal points. The construction follows [2AM’s hair study](https://youtu.be/3guG5h5jX-E). The artist reconstructs a possible workflow. The Blender exercise and checks below are project adaptations.

## Plan the silhouette before cutting

1. [Crown and shoulder clearance · 2:05](https://youtu.be/3guG5h5jX-E?t=125). On the hair map, draw each broad mass from its root to its tip. Mark where it leaves the head, where a smaller lock peels away and which gaps should show daylight. In profile, take the back mass out past the dressed shoulder before turning it down. Check the raised shoulder in guard.
2. [Base · 3:05](https://youtu.be/3guG5h5jX-E?t=185). Fit the upper half of a subdivided cube to the crown. Work on front and back separately so you can see the inside. Reserve matching edges at their join. Extrude the lower boundary down, divide it into broad strips and give them depth inward. Preserve the outer outline. Leave a rectangular opening for each lock you plan to attach later.
3. [Shape · 4:14](https://youtu.be/3guG5h5jX-E?t=254). Start with a thick rectangular section. Set width in front view and thickness in profile. Block in the widest part, the bend and the taper with a few rings. Add rings where curvature changes, especially before a hooked tip. For a twist, place the origin at the root on the unrigged lock, apply rotation and scale, then use Simple Deform → Twist along its length. Keep the root aligned with its opening. Use Grab to adjust the arc from side, rear and three-quarter views. An edge-on lock that disappears needs depth or a change of roll.

## Choose the junction

| What the art shows | How to build it | What to inspect |
|---|---|---|
| [A lock continuing from the crown · 6:38](https://youtu.be/3guG5h5jX-E?t=398) | Keep it editable until the arc works. Remove facing caps, join the objects, then bridge two spaced boundary loops with equal vertex counts. For coincident matching rims, weld corresponding pairs directly. | Trace one longitudinal edge through the join. Correct a spiral by shifting the bridge correspondence. Redistribute a crowded transition ring before adding detail. |
| [A branch leaving a parent · 7:08](https://youtu.be/3guG5h5jX-E?t=428) | Remove a side quad. For a slanted start, extrude its upper edge diagonally out and down, fill both cheeks and extrude the remaining opening as a tube. Alternatively extrude the four-edge boundary directly. Taper and bend the child separately. | Inspect inside the fork. A face sealing the base of the child is an internal wall. Keep the first ring clear of the parent as it bends. |
| [Two tips sharing a stem · 9:25](https://youtu.be/3guG5h5jX-E?t=565) | Rip only the last rows along the split. Shape two unequal points, fill the exposed inner sides back to the crotch and bring the tips into the same depth range in profile. | Check the negative space between points at portrait size. Inspect the fork from below for an open slit or a pinched face. |

[Variation and coverage · 14:50](https://youtu.be/3guG5h5jX-E?t=890). Vary attachment height, bend and tip shape only where the design calls for it. Hide the front half to check the back, then reverse. Look up under the fringe and behind the ears. Where the head mask ends, fill unintended gaps with an inner lock or lining. Preserve the gaps drawn between tips. Check the crown from above before joining the halves.

## Mark seams while each lock is accessible

[Seam demonstration · 12:48](https://youtu.be/3guG5h5jX-E?t=768). In edge select mode, mark a complete ring around each lock root, including every child. Run two seams along opposite sides to separate the outward and inward faces. Meet at a pointed tip or connect across a blunt end. Check the seam ring again after bridging. Keep the geometry welded.

- Unwrap one parent and child first. Select a UV island on the child. If selection reaches the parent, trace the root ring. If it wraps onto the reverse, trace both long seams through the tip. Check for accidental crosscuts on one-face-wide strips.
- Align the strips root to tip and inspect a checker through twists. Keep unique atlas space for asymmetric paint and baking. The video's optional mirrored overlap conflicts with the project's non-overlapping atlas.
- [Color preview · 19:25](https://youtu.be/3guG5h5jX-E?t=1165). Judge the base gradient, vertical darkening and inner tint separately. For a game asset, test the intended atlas or shader on the moving head. Keep cast shadows off the face texture.

### Small Blender test

Make a four-sided parent with five rectangular rings, a capped top and a pointed bottom. Replace one side quad between rings two and three with a child tube of three new rings ending in a point. Mark the top cap perimeter, the child root and two opposite longitudinal seams on each tube down to its point.

In Blender 5.3.1 this example gave one closed surface with 34 vertices, 68 edges and 36 faces. Angle Based unwrap gave five islands, one cap and two strips per tube. Clearing just the upper edge of the child root seam and unwrapping again gave four islands. The geometry still passed the manifold check. Use the island count only for this exercise.

## Checks before export

- [Cleanup · 17:40](https://youtu.be/3guG5h5jX-E?t=1060). Isolate the solid hair from the inverted outline hull and highlight strips. Inspect loose geometry, face orientation, non-manifold edges and self-intersections separately. Limit Merge by Distance to confirmed duplicate pairs. Check that nearby tips stayed separate. Recheck triangulated areas and UVs after export.
- Keep shared root weights continuous. Start a child with the parent's weights at the fork and blend toward its own chain only if it needs independent motion. Keep removable pieces separate. Preserve vertex bindings on installed meshes or rebuild the affected bindings before replacement.
- Compare [isolated and dressed views](hair-fit.md), then [evaluate motion](hair-motion-face.md) with the actual springs, collar and weapons. Check head turns, guard, sprint, attack and recovery. Report any contact frames and the exported triangle count. A closed mesh alone establishes neither clearance nor performance.
