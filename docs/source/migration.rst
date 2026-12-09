From v1 (``qespace_cef``) to v2 (``qespace_cft``)
=================================================

v1 is the package ``qespace_cef``, whose last release is 1.3.1, at the tag
``v1.3.1`` of the repository. v2 is ``qespace_cft``, used as
``import qespace_cft as cft``. A v1 script fails at the first call in v2,
not silently: every object and most names changed. This page says what a v1
script meets first, maps every public name of v1 to its v2 form, and shows
v1's quick start next to its v2 form.

The map is taken from v1's last state on ``main``, which went beyond the
release 1.3.1. Where 1.3.1 differs, a note says so. The experimental
scripts of ``qespace_cef/symbolic/`` have no v2 form.


What a v1 script meets first
----------------------------

1. **One object for the solved ion, built once.** ``CEFion(ion, cfp,
   Hfield)`` becomes ``cft.Ion(ion_data, parameters, Bxyz)``: immutable,
   everything computed on first access, nothing to call (ADR-0010). Another
   field is another ``Ion``: ``ion.with_field(Bxyz)``.
2. **Rows instead of loops.** Parameter values ``(N, K)`` or fields
   ``(N, 3)`` give N Hamiltonians at once, never both; temperatures and Q
   are rows ``(M,)``; results are ``[N] + [M] + core``, the core ending in
   the quantity the name gives (ADR-0011).
3. **The sign of the moment.** v1's moment is +gJ⟨J⟩ with the Zeeman term
   −gJ μB J·B; v2 follows CONV-0006, −gJ⟨J⟩ and +gJ μB J·B. Energies, the
   magnetization along the field, χ and the cross sections are the same;
   ⟨J⟩ and the eigenvectors in a field are their time-reversed partners:
   v2 at B equals v1 at −B.
4. **Eigenvectors as columns.** v1 returns the kets as rows; in v2,
   ``eigenvectors[..., :, n]`` is the n-th ket (CONV-0002). The square shape
   hides the change.
5. **Excitations as pairs.** v1's spectra return flat energies and weights;
   v2's return the weights only, ``[..., i, f]`` the excitation i → f, their
   energies ``ion.excitation_energies`` (CONV-0014, ADR-0012).
6. **Parameters by (l, m).** ``{'B20': 1.0, 'B4m3': 0.1}`` becomes
   ``CrystalFieldParameters([(2, 0), (4, -3)], [1.0, 0.1])``; the values
   are stored in meV, whatever ``units`` they were given in.
7. **χ in a field.** v1's ``susceptibility`` is the zero-field χ whatever
   field the ion has; v2's is dM/dB at the ion's field. At B = 0 they agree
   for a crystal field without odd ranks.
8. **Energies not shifted.** 1.3.1 shifts ``energies`` so that the ground
   state is 0; v2's are the eigenvalues of H (CONV-0014), and
   ``excitation_energies[..., 0, :]`` are measured from the ground state.


Objects and modules
-------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``Ion(ion_name)``, module ``ion``
     - ``IonData(name)``, module ``ion_data``
     - the free ion
   * - ``CEFpars(Bdict, units, pointGroup)``, module ``cefpars``
     - ``CrystalFieldParameters(indices, values, notation='stevens', units='meV', point_group='C1')``, module ``parameters``
     - one set ``(K,)`` or N sets ``(N, K)``; ``with_values(values)``
   * - ``CEFion(ion, cfp, Hfield, diagonalize=True)``, module ``cefion``
     - ``Ion(ion_data, parameters, Bxyz=(0, 0, 0))``, module ``ion``
     - immutable; ``with_field(Bxyz)``
   * - ``StevensBase(J)``, ``.O4m3()``, ``['4m3']``, ``implementedOps``, module ``cefmatrices``
     - ``StevensOperators(J)``, ``[4, -3]``, ``.stack(indices)``, module ``operators``
     - one instance per J; an index it doesn't implement raises ``ValueError``
   * - modules ``observables``, ``constants``, ``config``
     - the same names
     -
   * - module ``data_containers``
     - ``tables``
     - private
   * - ``from .x import *``; ``np``, ``C``, ``ArrayLike`` leaked
     - ``__all__`` in every module, explicit imports
     - ADR-0013, rule 10


The free ion: ``Ion`` → ``IonData``
------------------------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``name``, ``J``, ``gJ``
     - ``name``, ``J``, ``gJ``
     -
   * - ``J2p1``
     - –
     - no name for 2J + 1
   * - ``Alpha``, ``Beta``, ``Gamma``
     - ``alpha``, ``beta``, ``gamma``
     -
   * - ``mff(Q)``
     - ``form_factor(Qnorm)``
     -
   * - ``mffCoefficients``
     - ``form_factor_coefficients``
     - read-only


Parameters: ``CEFpars`` → ``CrystalFieldParameters``
----------------------------------------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``Bdict``, ``Bpars``, keys ``'B20'``, ``'B4m3'``
     - ``indices`` ``[(2, 0), (4, -3)]`` and ``values``
     - m < 0 the sine type (CONV-0001)
   * - ``units``
     - ``units`` (argument only)
     - the values are stored in meV
   * - ``pointGroup``, ``symmetry``
     - ``point_group``
     - stored, not used to restrict the parameters
   * - ``allowed_Bpars(pointGroupName)`` → ``['B20', ...]``
     - ``parameters.allowed(point_group)`` → ``[(2, 0), ...]``
     - a module function


The solved ion: ``CEFion`` → ``Ion``
-------------------------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``ion``, ``cfp``
     - ``ion_data``, ``parameters``
     -
   * - ``Hfield``
     - ``Bxyz``
     - B in T (CONV-0006); ``(3,)`` or ``(N, 3)``
   * - –
     - ``values``
     - the parameter values of each row
   * - ``Jval``
     - ``ion_data.J``
     -
   * - ``diagonalize(Eimag_precision)``
     - –
     - nothing to call; in 1.3.1 also ``sortWithE``, ``shiftToZero``
   * - ``hamiltonian``, ``energies``
     - ``hamiltonian``, ``energies``
     - ``energies`` not shifted (change 8)
   * - ``excitation_energies``, E_n − E_0
     - –
     - in ``summary``; the name is now E_f − E_i; not in 1.3.1
   * - spectra's energies, E_f − E_i
     - ``excitation_energies``
     - ``[..., i, f]``
   * - ``eigenvectors``, kets as rows
     - ``eigenvectors``, kets as columns
     - CONV-0002
   * - ``Jx``, ``Jy``, ``Jz``, ``J``
     - ``Jxyz``
     - in the eigenbasis, ``(3, 2J+1, 2J+1)``
   * - ``magnetic_moment``, +gJ⟨J⟩
     - ``magnetic_moment``, −gJ⟨J⟩
     - the sign of CONV-0006
   * - ``freeionkets``
     - ``basis_labels``
     -
   * - ``get_degeneracies()``
     - ``get_degeneracies(index=None)``
     - ``index`` along N
   * - ``summary(evecs=True, precision=3)``
     - ``summary(index=None, show_eigenvectors=True, precision=3)``
     - prints the row's values and field first; not in 1.3.1


Operators: ``cefmatrices`` → ``operators``
-------------------------------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``J_x``, ``J_y``, ``J_z``
     - the same
     - CONV-0005
   * - ``J_plus``, ``J_minus``
     - ``J_p``, ``J_m``
     -
   * - ``StevensBase(J).O4m3()``
     - ``StevensOperators(J)[4, -3]``
     - read-only


Observables
-----------

All take the ``Ion`` first, as ``ion``, then ``temperature`` (one value or
rows), then the other conditions and settings; every one is taken at the
``Ion``'s field.

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``boltzman_population(energies, temperature)``
     - ``boltzmann_population(ion, temperature)``
     -
   * - ``thermodynamics(cefion, T)`` → ``(Z, U, F, S, Cv)``
     - ``thermodynamics(ion, temperature)``
     - a named tuple: ``partition_function``, ``internal_energy``,
       ``free_energy``, ``entropy``, ``heat_capacity``
   * - ``magnetization(cefion, temperature, Hfield)``
     - ``magnetization(ion, temperature)``
     - the field is the ``Ion``'s
   * - ``susceptibility(cefion, temperatures, method='perturbation')``; in
       1.3.1 also ``Hfield_direction``
     - ``susceptibility(ion, temperature)``
     - the tensor, ``(3, 3)`` per row; no ``method``; dM/dB at the ion's
       field (change 7)
   * - ``spectral_weight(cefion, temperature, Q, scheme, Ei, B_iso)``, in
       1.3.1 only
     - ``scattering_weights``, ``cross_section_crystal``,
       ``cross_section_powder``, below
     - weights only (change 5)
   * - ``scattering_function(cefion, temperature)`` → ``(energies, weights)``
     - ``scattering_weights(ion, temperature)``
     - weights only, ``(2J+1, 2J+1, 3, 3)`` per row (change 5); not in 1.3.1
   * - ``cross_section_crystal(cefion, temperature, Q, Ei, u2)``
     - ``cross_section_crystal(ion, temperature, Qxyz, E_incident, u2)``
     - ``(2J+1, 2J+1)`` per row; NaN out of the neutron's reach (ADR-0012);
       not in 1.3.1
   * - ``cross_section_powder(cefion, temperature, Qnorm, Ei, u2)``
     - ``cross_section_powder(ion, temperature, Qnorm, E_incident, u2)``
     - as above
   * - ``magnetization_exchange(…, lam, precision, max_iterations)``
     - –
     - not in v2 yet; 1.3.1 has no ``max_iterations``
   * - ``gtensor(cefion)``
     - ``g_tensor(ion, level=0)``
     - a named tuple: ``G`` = g gᵀ, ``principal_values``, ``principal_axes``,
       none depending on the basis inside the doublet (CONV-0017); v1's g
       did, and its ``abs()`` made even g gᵀ wrong in a general basis
       (AUDIT P4, P17). Any doublet level, not only the ground one; the
       ``Ion`` at zero field, else ``ValueError``


Constants and config
--------------------

.. list-table::
   :header-rows: 1

   * - v1
     - v2
     - Note
   * - ``uB`` (meV/T)
     - ``mu_B``
     -
   * - ``uB_SI`` (J/T)
     - –
     - private
   * - ``K2meV``, ``meV2K``
     - ``k_B`` (meV/K), ``1 / k_B``
     -
   * - ``invcm2meV``, ``gamma_n``, ``r0``, ``gamma_r0_sq``
     - the same
     - 1.3.1 has only ``invcm2meV``
   * - ``config.rtol``, ``config.E_floor``
     - the same
     - CONV-0015; not in 1.3.1
   * - –
     - ``config.log_level``
     - which log messages leave the package (ADR-0009)


The quick start, v1 and v2
--------------------------

v1.3.1's quick start, from its ``README.md``:

.. code-block:: python

   import numpy as np
   import qespace_cef as qc

   ion = qc.Ion('Ce')                                    # Ce3+, J = 5/2
   cfp = qc.CEFpars(dict(B20=0.5, B40=0.01, B44=0.1), units='meV')
   cef = qc.CEFion(ion, cfp, Hfield=[0, 0, 0])           # field in T; diagonalised on creation

   cef.energies                 # eigenenergies in meV, shifted so the ground state is 0
   cef.get_degeneracies()       # [[energy, degeneracy], ...]: three Kramers doublets here

   qc.gtensor(cef)                                       # g-tensor of the ground doublet
   qc.magnetization(cef, 2.0, [0, 0, 1])                 # T = 2 K, H = 1 T along z
   Z, U, F, S, Cv = qc.thermodynamics(cef, np.linspace(1, 300, 300))  # T in K

The same in v2:

.. code-block:: python

   import numpy as np
   import qespace_cft as cft

   ce = cft.IonData("Ce")  # Ce3+, J = 5/2
   parameters = cft.CrystalFieldParameters([(2, 0), (4, 0), (4, 4)], [0.5, 0.01, 0.1], units="meV")
   ion = cft.Ion(ce, parameters)  # zero field; computed on first access, nothing to call

   ion.energies  # eigenvalues of H in meV, not shifted (CONV-0014)
   ion.get_degeneracies()  # [[energy, degeneracy], ...]: three Kramers doublets here

   cft.g_tensor(ion).principal_values  # g-tensor of the ground doublet: g_i ascending, (3,)
   cft.magnetization(ion.with_field([0, 0, 1]), 2.0)  # B = 1 T along z, T = 2 K: M in muB, (3,)
   td = cft.thermodynamics(ion, np.linspace(1, 300, 300))  # T in K; td.entropy in k_B
