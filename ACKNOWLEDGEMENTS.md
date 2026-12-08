# Acknowledgements

## Project history and agentic coding
*In an attempt to shed light on the history of the package and how agentic coding was employed.*

The diagrammatic history of the project:
`qespace_cft <- qespace_cef <- crysfipy (MS) <- crysfipy (Czechia)`

I (MS) wanted to learn about CEF calculations around 2020, when I had not heard of PyCrystalField and only knew McPhase.
As a big fan of Python I searched PyPI and found `crysfipy`, implemented by Czech scientists and friends: Petr Čermák and his team.
I forked the project and adapted it to my use case, with a major development: the calculation of the neutron scattering intensity for a single crystal,
that is, expanding on the idea of the powder average. I used it for two publications (CePdAl3 and ErFeO3) as `crysfipy-v1.2`.
Later, I realized that this project would be a great piece in my broader suite of Python software, `qespace`.

With the help of Claude Code I polished `crysfipy`, continued the versioning, but renamed it to `qespace_cef` and released it as `v1.3`.
Claude let me know of some critical bugs: wrong units in thermodynamic functions, errors in calculating magnetic susceptibility.
This was unexpected, as I had tested those against reported values, albeit not very critically, as I didn't publish those values.
I started to fix the bugs with Claude's extensive help, while reviewing every line of code myself.

During that process I realized that reviewing every line of code is not efficient. I could design extensive tests, based on physics (angular momentum operator algebra, and formulas) and other packages (PyCrystalField, Sunny), which would do a much better job than my review.
I could design the system architecture and the physical conventions driving the development of the package, which is how the `decisions` folder was created.
This allowed me to think more about physics and the meaning of objects and functions rather than implementation.

This made a large conceptual jump for me in the method of working. I still read every file, with a bit less care about unit testing, but still glance over them.
I convinced myself that the big tests with other software and with analytical formulas are the real deal, while unit tests are more for debugging.

The effort described in the last two paragraphs resulted in `v2` and, once again, in renaming the package, to `qespace_cft`.
I think about names and purpose a lot, so renaming happens often with me.
