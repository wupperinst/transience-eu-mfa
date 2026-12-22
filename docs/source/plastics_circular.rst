******************************
Plastics: circular mode
******************************

Design
========================

The circular mode of the plastics sub-module tracks plastics through
*reuse cycles* and *mechanical recycling cycles*. It is meant for
products where these loops matter, for example PET beverage bottles
that are refilled several times, then recycled into new bottles,
possibly several times. Compared to the standard plastics sub-module
(see :doc:`plastics`), the circular mode:

*   adds two indices: the reuse cycle (z) of a product and the mechanical
    recycling cycle (x) of the polymer it contains;

*   adds two processes: "Reuse" (9), which sends utilised end-of-life
    products back to the end use stock, and "Recyclate market" (10),
    which sends recyclates from mechanical recycling back to the
    "Polymer market";

*   computes the model step by step over time, because the material
    reused or recycled in one time step re-enters the system in the next
    time step, one cycle higher. Time steps can be sub-annual (e.g.
    quarters);

*   caps the number of cycles: products are no longer reused after
    ``MaxReuseCycles`` reuse cycles, and polymers are no longer
    mechanically recycled after ``MaxMechanicalRecyclingCycles``
    recycling cycles.

The circular mode is switched on in the ``customization`` section of the
config file:

.. code-block:: yaml

    model_class: 'plastics'
    scenario: 'CE-PET_fd'
    variant: 'R3'

    customization:
      model_driven: 'final_demand' # options: production, final_demand, final_demand_with_start_value_and_growth_rate
      circular: True # Enable recycling- and reuse-specific features (cycles of recycled and reused plastics)
      lifetime_model_name: 'FixedLifetime'
      end_use_sectors: 'PET-packaging'
      waste_not_for_recycling: []

The code is in ``src/plastics/plastics_definition_circular.py``
(dimensions, processes, flows, stock and parameters) and
``src/plastics/plastics_mfa_system_circular.py`` (computations). The
figure below presents a simplified view of the circular mode, with its
reuse cycles and mechanical recycling loops.

.. _plastics-circular-diagram:

.. figure:: img/EU-MFA_CE_flow-diagram.png
   :class: without-border
   :width: 750px
   :alt: Simplified diagram for the circular mode of the plastics sub-module

   Simplified diagram for the circular mode of the plastics sub-module

The general explanations given for the standard plastics sub-module
also apply here: flows and parameters are indexed (e.g. (r,t,s,p,e)),
missing input data is set to zero, "polymers" are not yet processed
into products while "plastics" are contained in products, and the
element index (e) is available but not currently used.


Configuration
========================

The following items of the config file are relevant for the circular mode.

``customization: circular``
    ``True`` switches the circular mode on. The default is ``False``
    (standard plastics sub-module).

``customization: model_driven``
    Selects the exogenous driver of the model:

    *   ``final_demand``: the parameter ``FinalDemand`` gives the products
        entering the end use stock. Final demand is met by new plastics
        and reused products. The flows upstream of the stock (plastics
        manufacturing, polymer market) are calculated backwards.

    *   ``final_demand_with_start_value_and_growth_rate``: as
        ``final_demand``, but the final demand is built during the run
        from its value in the first time step (``start_value``) and its
        growth rate per time step (``growth_rate``).

    *   ``production``: the parameter ``DomesticDemand`` gives the demand
        of the processing industries for polymers (primary polymers and
        recyclates), as in the standard plastics sub-module. The flows are
        calculated downstream from the polymer market. Reused products
        enter the end use stock *in addition to* the new plastics.

``customization: lifetime_model_name``
    The lifetime model of the end use stock: ``'FixedLifetime'``,
    ``'NormalLifetime'``, ``'FoldedNormalLifetime'`` or
    ``'LogNormalLifetime'``. For the last three, the standard deviation is
    30% of the mean lifetime, as in the standard plastics sub-module.
    ``'WeibullLifetime'`` is not supported.

``customization: end_use_sectors``
    Selects the file ``end_use_sectors_<end_use_sectors>.csv`` defining
    the sectors (s), e.g. ``PET-packaging``.

``customization: waste_not_for_recycling``
    List of the waste categories (w) that are not recycled (see process 6).
    If empty, all waste categories go to recycling.

``variant``
    Optional. For each parameter, the file ``<Parameter>_<variant>.csv``
    is used if it exists in ``input/datasets``, otherwise
    ``<Parameter>.csv``. For example, with ``variant: 'R3'`` the model reads
    ``FinalDemand_R3.csv`` and ``Lifetime.csv``. Results are saved in
    ``data/<scenario>_plastics/output_<variant>`` (or ``output`` if no
    variant is given), unless ``output_path`` is set in the config.

Time steps
    The time steps are the items of ``time_in_years.csv``, which may be
    sub-annual, e.g. ``2018, 2018.25, 2018.5, ...``. Flows are annual rates
    (e.g. tonnes per year) and the stock is a mass (e.g. tonnes). Material
    sent to reuse or to the recyclate market in one time step re-enters the
    system in the next time step (the next item of the time dimension).
    The file ``age_cohorts.csv`` must contain the same items as
    ``time_in_years.csv``.


Indices
========================

The following table presents the dimensions indexing the parameters and
variables of the circular mode. Compared to the standard plastics
sub-module, the indices x and z are added, and the trade partner region
has its own index (o).

.. csv-table::
    :header-rows: 1
    :file: tables/indices_plastics_circular.csv

Parameters
========================

The following table presents all input parameters expected by the
circular mode. Each parameter is read from ``input/datasets/<Parameter>.csv``
(or ``<Parameter>_<variant>.csv``, see `Configuration`_).

Parameters marked "Interpolated" can be given for a few time steps only:
values between the first and the last non-zero time steps are linearly
interpolated. Values before the first and after the last non-zero time
step are not extrapolated and stay zero. Zero values between two non-zero
time steps are treated as missing and overwritten by the interpolation.
The other parameters must be given for every time step.

.. csv-table::
    :header-rows: 1
    :file: tables/parameters_plastics_circular.csv

Variables
========================

The following table presents the flows and the stock calculated by the
model, with their names in the code. These names are the ones to use
in the config file to export selected flows (``csv_selected_flows``) or
stocks (``csv_selected_stocks``).

.. csv-table::
    :header-rows: 1
    :file: tables/variables_plastics_circular.csv

Processes
========================

The following presents the equations governing each of the processes of
the circular mode (see the simplified view in :ref:`plastics-circular-diagram`).
For each process we provide a short
description in plain English, an explanation of the exogenous parameters
and model variables, and an algebraic formulation of the equations
governing the process.

All equations apply to one time step t. The model goes through the time
steps in order. At the beginning of each time step t (except the first
one), the material sent to reuse and to the recyclate market in the
previous time step t-1 re-enters the system, one cycle higher:

.. code-block:: text

    # Reuse: reuse cycle z becomes z+1
    F_9_4_Reused[t, z+1] = F_5_9_Reuse[t-1, z]      for z = 0 ... Nz-2
    F_9_4_Reused[t, z=0] = 0

    # Mechanical recycling: recycling cycle x becomes x+1
    F_10_1_Recyclate[t, x+1] = F_8_10_Recyclate[t-1, x]      for x = 0 ... Nx-2
    F_10_1_Recyclate[t, x=0] = 0

where Nz and Nx are the numbers of items of the reuse cycle and
mechanical recycling cycle dimensions.

The demand side (processes 1 to 3) is computed differently depending on
``model_driven``. Both cases are described below. The stock and waste
side (processes 4 to 10) is the same in both cases.

Process (1) "Polymer market"
--------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The demand of the processing industries for polymers is met with
primary polymers (recycling cycle x = 0) and recyclates from mechanical
recycling (x >= 1). The recyclates come from the "Recyclate market"
(process 10). If there are more domestic recyclates than needed to meet
the recycled content, the surplus leaves the system (e.g. exported). If
there are fewer, the missing recyclates are imported.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Recyclate shares* (RecyclateShare) sets the recycled
content in the demand for polymers. In production-driven mode, the
exogenous parameter *Domestic demand for polymers* (DomesticDemand)
gives this demand.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Primary polymers* (F_1_2_Primary) and *Recyclates* (F_1_2_Recyclate)
are the inputs to manufacturing. *Domestic polymers* (F_0_1_Domestic)
are the primary polymers entering the system. *Recyclates to/from
outside the system* (F_1_0_Recyclate) is positive for a surplus of
domestic recyclates and negative for imported recyclates. All recyclates
keep their mechanical recycling cycle (x).

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Production-driven (``model_driven: production``):

.. code-block:: text

    RecycledContent = DomesticDemand * RecyclateShare
    F_1_2_Primary[x=0] = DomesticDemand - RecycledContent
    F_0_1_Domestic = F_1_2_Primary

    # Recycled content taken from the domestic recyclates, keeping their cycle distribution
    Recyclates_total = sum[ F_10_1_Recyclate[x] for x in cycles ]
    Ratio = RecycledContent / Recyclates_total          (0 if Recyclates_total = 0)
    F_1_2_Recyclate[x] = F_10_1_Recyclate[x] * Ratio
    F_1_0_Recyclate[x] = F_10_1_Recyclate[x] - F_1_2_Recyclate[x]

    # Without domestic recyclates, the recycled content is imported as recyclates of cycle x=1
    if Recyclates_total = 0:
        F_1_2_Recyclate[x=1] = RecycledContent
        F_1_0_Recyclate[x=1] = - RecycledContent

Final-demand-driven (``model_driven: final_demand`` or
``final_demand_with_start_value_and_growth_rate``): the domestic input to
manufacturing (DomesticInputManufacturing, see process 2) is calculated
backwards from the final demand, and split into primary and recycled
content:

.. code-block:: text

    F_1_2_Primary[x=0] = DomesticInputManufacturing[x=0]
    RecycledContent = sum[ DomesticInputManufacturing[x] for x in cycles ] - DomesticInputManufacturing[x=0]
    F_0_1_Domestic = F_1_2_Primary

    Ratio = RecycledContent / sum[ F_10_1_Recyclate[x] for x in cycles ]      (0 if no recyclates)
    F_1_2_Recyclate[x] = F_10_1_Recyclate[x] * Ratio
    F_1_0_Recyclate[x] = F_10_1_Recyclate[x] * (1 - Ratio)

    # First time step: no recyclates yet
    F_1_2_Primary[t0, x=0] = sum[ DomesticInputManufacturing[t0, x] for x in cycles ]
    F_1_2_Recyclate[t0] = 0

Process (2) "Plastics manufacturing"
---------------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Polymers (primary or recyclates) are formed into plastic products or
parts. New plastic products are also imported and exported. The
mechanical recycling cycle (x) of the polymers is kept in the products.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameters *Absolute import new plastics* (ImportNew) and *Absolute
export new plastics* (ExportNew) give the trade in new plastic products.
In production-driven mode, the parameters *Import rate new plastics*
(ImportRateNew) and *Export rate new plastics* (ExportRateNew) add trade
calculated as a rate of the domestic input to manufacturing.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Import new plastics* (F_0_2_ImportNew) and *Export new plastics*
(F_2_0_ExportNew) are the total import and export of each region.
*New plastics* (F_2_3_NewPlastics) results from the mass balance of the
process. Traded products have no recycling cycle of their own: net
imports are given the same cycle distribution (x) as the domestic
material.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Production-driven:

.. code-block:: text

    DomesticInputManufacturing[x] = F_1_2_Primary[x] + F_1_2_Recyclate[x]
    DomesticInput_total = sum[ DomesticInputManufacturing[x] for x in cycles ]

    F_0_2_ImportNew = sum[ ImportNew[o,r] + DomesticInput_total * ImportRateNew[o,r] for o in regions ]
    F_2_0_ExportNew = sum[ ExportNew[r,o] + DomesticInput_total * ExportRateNew[r,o] for o in regions ]
    NetImport = F_0_2_ImportNew - F_2_0_ExportNew

    # Mass balance, net imports distributed like the domestic input
    F_2_3_NewPlastics[x] = DomesticInputManufacturing[x] * (1 + NetImport / DomesticInput_total)
    # (if DomesticInput_total = 0: F_2_3_NewPlastics[x=0] = NetImport)

Final-demand-driven (backwards from process 3):

.. code-block:: text

    F_0_2_ImportNew = sum[ ImportNew[o,r] for o in regions ]
    F_2_0_ExportNew = sum[ ExportNew[r,o] for o in regions ]
    NetImport = F_0_2_ImportNew - F_2_0_ExportNew

    # Mass balance, net imports distributed like the new plastics
    NewPlastics_total = sum[ F_2_3_NewPlastics[x] for x in cycles ]
    DomesticInputManufacturing[x] = F_2_3_NewPlastics[x] * (1 - NetImport / NewPlastics_total)
    # (if NewPlastics_total = 0: DomesticInputManufacturing[x=0] = - NetImport)

Process (3) "Plastics market"
--------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

As in the standard plastics sub-module, this process distributes the
new plastics between regions according to market shares. New plastics
enter the end use stock in their first use (reuse cycle z = 0).

In final-demand-driven mode, this is where the final demand is split
between new plastics (by mechanical recycling cycle x) and reused
products. The part of the final demand covered by recycled content has
the same cycle distribution as the recyclates arriving on the "Polymer
market". Reused products replace new plastics of the same recycling
cycle (x).

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Market share* (MarketShare) gives the share of each
region in the new plastics of another region. In final-demand-driven
mode, the exogenous parameter *Final demand* (FinalDemand), or
*start_value* and *growth_rate*, gives the products entering the end use
stock, and the parameter *Recyclate shares* (RecyclateShare) gives their
recycled content.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*New plastics entering the stock* (F_3_4_NewPlastics) are indexed by x
and z, but only z = 0 has values.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Production-driven:

.. code-block:: text

    F_3_4_NewPlastics[R, x, z=0] = sum[ F_2_3_NewPlastics[r, x] * MarketShare[r,R] for r in regions ]

Final-demand-driven:

.. code-block:: text

    # Final demand built from start value and growth rate (final_demand_with_start_value_and_growth_rate only)
    FinalDemand[t0] = start_value[t0]
    FinalDemand[t] = FinalDemand[t-1] * (1 + growth_rate[t])

    # First time step: final demand met entirely with new primary plastics
    F_3_4_NewPlastics[t0, x=0, z=0] = FinalDemand[t0]

    # Other time steps
    Reused[x] = sum[ F_9_4_Reused[x, z] for z in reuse cycles ]
    F_3_4_NewPlastics[x=0, z=0] = FinalDemand * (1 - RecyclateShare) - Reused[x=0]
    ShareCycle[x] = F_10_1_Recyclate[x] / sum[ F_10_1_Recyclate[x] for x in cycles ]
    F_3_4_NewPlastics[x>=1, z=0] = FinalDemand * RecyclateShare * ShareCycle[x] - Reused[x]
    # (if there are no recyclates: F_3_4_NewPlastics[x>=1] = 0)

    # Backwards to manufacturing
    F_2_3_NewPlastics[R, x] = sum[ F_3_4_NewPlastics[r, x, z] * MarketShare[r,R] for r in regions, z in reuse cycles ]

Process (4) "End use stock"
-------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

New and reused products enter the end use stock and leave it at the end
of their lifetime. The stock is tracked by age cohort (c), reuse cycle (z)
and mechanical recycling cycle (x). It is computed step by step, cohort
by cohort: in each time step, each cohort loses the share given by the
lifetime distribution for its age.

A share of the outflow (the *deprived volumes*) is not reachable for
waste collection, e.g. products stored in a basement. Deprived volumes
stay in the stock, in their own age cohort, and go through the lifetime
distribution again in the next time steps. With a fixed lifetime, a
cohort that has outlived its lifetime leaves the stock completely in the
next time step, except for its deprived share again: the deprived volumes
of a cohort therefore decrease geometrically over time.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Lifetime* (Lifetime) is the mean lifetime of the products
in years, used by the lifetime model set in the config
(``lifetime_model_name``). For the normal, folded normal and log-normal
lifetime models, the standard deviation is 30% of Lifetime. The
parameter *Deprived rate* (DeprivedRate)
is the share of the outflow that stays in the stock.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The *End use stock* (S_4) is a mass. *EOL plastics* (F_4_5_EOLPlastics)
is the outflow net of deprived volumes. Stock and outflow by age cohort
are also available (see `Outputs and export`_).

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # sf[t,c]: survival factor, share of cohort c still in stock at time t (from the lifetime model)
    # dt[t]: length of time step t in years (e.g. 0.25 for quarterly steps)

    Inflow = F_3_4_NewPlastics + F_9_4_Reused

    # Mass leaving each older cohort c < t, before deprivation
    LeavingShare[c] = (sf[t-1,c] - sf[t,c]) / sf[t-1,c]      (1 if sf[t-1,c] = 0)
    Outflow[c] = S_4_by_cohort[t-1, c] * LeavingShare[c]
    # Mass leaving the new cohort c = t in its first time step
    Outflow[t] = Inflow[t] * dt[t] * (1 - sf[t,t])

    # Deprived volumes stay in the stock
    OutflowNet[c] = Outflow[c] * (1 - DeprivedRate)
    S_4_by_cohort[t, c] = S_4_by_cohort[t-1, c] - OutflowNet[c]      for c < t
    S_4_by_cohort[t, t] = Inflow[t] * dt[t] - OutflowNet[t]
    S_4[t] = sum[ S_4_by_cohort[t, c] for c in cohorts ]

    # Outflow as annual rate
    F_4_5_EOLPlastics[t] = sum[ OutflowNet[c] for c in cohorts ] / dt[t]

Without deprived volumes, these equations give the same results as the
inflow-driven stock model of flodym.

Process (5) "Waste collection"
----------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

As in the standard plastics sub-module, EOL plastics are collected or
littered, and collected EOL plastics are utilised (sent further) or go to
the default unsorted waste treatment. In the circular mode, utilised EOL
products are either reused or sent to sorting. Reuse is only possible for
products that have not yet reached the maximum number of reuse cycles.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Collection rates* (EoLCollectionRate), *Utilisation rates*
(EoLUtilisationRate), *Reuse rates* (ReuseRate) and *Maximum number of
reuse cycles* (MaxReuseCycles).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Littering* (F_5_0_Littering), *Default unsorted waste treatment*
(F_5_0_DefaultTreatment), *Reuse* (F_5_9_Reuse) and *Recovered EOL
plastics* (F_5_6_RecoveredEOL), all indexed by x and z.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    Collected = F_4_5_EOLPlastics * EoLCollectionRate
    Utilised = Collected * EoLUtilisationRate

    F_5_0_Littering = F_4_5_EOLPlastics - Collected
    F_5_0_DefaultTreatment = Collected - Utilised

    # Reuse, capped by the number of reuse cycles
    ReuseRate[z] = ReuseRate      if z < MaxReuseCycles
                   0              otherwise
    F_5_9_Reuse[z] = Utilised[z] * ReuseRate[z]
    F_5_6_RecoveredEOL[z] = Utilised[z] - F_5_9_Reuse[z]

Process (6) "Waste sorting"
-----------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

As in the standard plastics sub-module, recovered EOL plastics are sorted
into waste categories, which are either for recycling or not.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Sorting rates* (SortingRate), and the list of waste categories not for
recycling in the config (``waste_not_for_recycling``).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Sorted EOL plastics* (F_6_7_SortedEOL) and *Not for recycling*
(F_6_0_NotForRecycling), indexed by x and z.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    SortedWaste[w] = F_5_6_RecoveredEOL * SortingRate[w]

    for w in waste categories:
        if w in waste_not_for_recycling:
            F_6_7_SortedEOL[w] = 0
            F_6_0_NotForRecycling[w] = SortedWaste[w]
        else:
            F_6_7_SortedEOL[w] = SortedWaste[w]
            F_6_0_NotForRecycling[w] = 0

Process (7) "Sorted waste market"
-------------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

As in the standard plastics sub-module, sorted waste is imported and
exported. From here on, the reuse cycle (z) is no longer tracked: sorted
waste is summed over z. Imported sorted waste is given the same
mechanical recycling cycle distribution (x) as the domestic sorted waste.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Import rate sorted waste* (ImportRateSortedWaste) and *Export rate
sorted waste* (ExportRateSortedWaste).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Import sorted plastic waste* (F_0_7_ImportSorted), *Export sorted
plastic waste* (F_7_0_ExportSorted), and *Sorted EOL plastics*
(F_7_8_SortedEOL), the sorted waste recycled domestically, indexed by x.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # Domestic sorted waste by waste category and recycling cycle
    DomesticSorted[w, x] = sum[ F_6_7_SortedEOL[w, x, z] for z in reuse cycles ]
    SortedEOL_agg = sum[ DomesticSorted[w, x] for w in waste categories, x in cycles ]

    # Import, distributed over x like the domestic sorted waste
    F_0_7_ImportSorted[o, r, w] = SortedEOL_agg * ImportRateSortedWaste[o, r, w]
    ShareCycle[x] = sum[ DomesticSorted[w, x] for w ] / SortedEOL_agg
    SortedInclImports[w, x] = DomesticSorted[w, x] + sum[ F_0_7_ImportSorted[o, r, w] for o in regions ] * ShareCycle[x]

    # Export
    F_7_0_ExportSorted[r, o, w] = sum[ SortedInclImports[w, x] for x in cycles ] * ExportRateSortedWaste[r, o, w]

    # Net domestic flow of sorted waste
    F_7_8_SortedEOL[w, x] = SortedInclImports[w, x] * (1 - sum[ ExportRateSortedWaste[r, o, w] for o in regions ])

Process (8) "Recycling"
------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Sorted waste is recycled into secondary raw materials, with some losses.
The secondary raw material ``Granulate`` is the output of mechanical
recycling: it goes to the "Recyclate market" (process 10) and comes
back to the "Polymer market". The other secondary raw materials (e.g.
from chemical recycling) leave the system. Material that has reached the
maximum number of mechanical recycling cycles is no longer recycled and
ends up in the losses.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Recycling conversion rates* (RecyclingConversionRate) and *Maximum
number of mechanical recycling cycles* (MaxMechanicalRecyclingCycles).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Recyclates from mechanical recycling* (F_8_10_Recyclate), *Other
secondary raw materials* (F_8_0_ProcessedEOL) and *Recycling losses*
(F_8_0_Losses), indexed by x.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # Conversion rates, capped by the number of mechanical recycling cycles
    RecyclingConversionRate[w, m, x] = RecyclingConversionRate[w, m]      if x < MaxMechanicalRecyclingCycles
                                       0                                  otherwise

    Recycled[m, x] = sum[ F_7_8_SortedEOL[w, x] * RecyclingConversionRate[w, m, x] for w in waste categories ]
    F_8_0_Losses[x] = sum[ F_7_8_SortedEOL[w, x] for w ] - sum[ Recycled[m, x] for m ]

    F_8_10_Recyclate[x] = Recycled[m='Granulate', x]
    F_8_0_ProcessedEOL[m, x] = Recycled[m, x]      for m other than 'Granulate'
    F_8_0_ProcessedEOL[m='Granulate', x] = 0

Process (9) "Reuse"
------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Products sent to reuse in one time step go back to the end use stock in
the next time step, one reuse cycle higher. They keep their mechanical
recycling cycle (x).

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

None.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Reused plastic products* (F_9_4_Reused).

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    F_9_4_Reused[t, z+1] = F_5_9_Reuse[t-1, z]
    F_9_4_Reused[t, z=0] = 0

Process (10) "Recyclate market"
-----------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Recyclates from mechanical recycling in one time step are available on
the "Polymer market" in the next time step, one mechanical recycling
cycle higher. They lose their reuse cycle (z), which is not tracked after
waste sorting.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

None.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Recyclates to the polymer market* (F_10_1_Recyclate).

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    F_10_1_Recyclate[t, x+1] = F_8_10_Recyclate[t-1, x]
    F_10_1_Recyclate[t, x=0] = 0


Outputs and export
========================

The export of results is set in the config file, as for the standard
plastics sub-module:

*   ``do_export: csv: True`` exports all flows and stocks.

*   ``selected_export: selected_flows: True`` exports only the flows listed
    in ``csv_selected_flows``, with the names given in `Variables`_. For
    example, the following list covers the reuse and recycling loops:

    .. code-block:: yaml

        csv_selected_flows:
          - 'Polymer market => PRIMARY Plastics manufacturing'
          - 'Polymer market => SECONDARY Plastics manufacturing'
          - 'Polymer market => RECYCLATE sysenv'
          - 'Plastics manufacturing => Plastics market'
          - 'Plastics market => End use stock'
          - 'Reuse => End use stock'
          - 'Waste collection => Reuse'
          - 'End use stock => Waste collection'
          - 'Waste collection => Waste sorting'
          - 'Sorted waste market => Recycling'
          - 'Recycling => Recyclate market'
          - 'Recyclate market => Polymer market'
          - 'Recycling => NON-MECH sysenv'
          - 'Recycling => LOSSES sysenv'

*   ``selected_export: slice_stocks: True`` exports the stocks listed in
    ``csv_selected_stocks`` (``'End use stock'``) for the time steps listed
    in ``csv_slice_stocks``, both in total and by age cohort. In the
    circular mode, both files include the mechanical recycling cycle (x)
    and the reuse cycle (z). The stock by age cohort includes the deprived
    volumes.

*   ``do_export: params: True`` exports all parameters after interpolation.

The flows and the stock keep the x and z indices in the exported files,
so that results can be analysed by cycle, e.g. how much of the stock has
already been reused once, or how much recyclate comes from a second
recycling.


Requirements, assumptions and known behaviour
===============================================

Requirements on the input data and config
--------------------------------------------

*   **Granulate**: the secondary raw material from mechanical recycling,
    which goes back to the "Recyclate market", must be called
    ``Granulate`` in ``secondary_raw_materials.csv`` and in the
    parameter RecyclingConversionRate. Other secondary raw materials leave
    the system.

*   **Cycle caps**: MaxReuseCycles must be smaller than the number of
    items in ``reuse_cycles.csv``, and MaxMechanicalRecyclingCycles must be
    smaller than the number of items in ``mechanical_recycling_cycles.csv``.
    Otherwise, material reaching the last cycle is reused or recycled
    again but has no higher cycle to go to, and is silently dropped. For
    example, with MaxReuseCycles = 20, ``reuse_cycles.csv`` needs at least
    21 items (0 to 20).

*   **Lifetime model**: ``lifetime_model_name`` must be
    ``'FixedLifetime'``, ``'NormalLifetime'``, ``'FoldedNormalLifetime'``
    or ``'LogNormalLifetime'``. The model only takes the mean lifetime
    (Lifetime) as input and sets the standard deviation to 30% of it.
    ``'WeibullLifetime'``, which needs a shape and a scale parameter, is not
    supported and stops the model with an error.

*   **Time and age cohorts**: ``age_cohorts.csv`` must contain the same
    items as ``time_in_years.csv``, in increasing order.

Assumptions
--------------

*   **Reuse cycle lost in recycling**: recycled plastics lose their reuse
    cycle index (z) after waste sorting. This is intended: a recyclate is a
    new material, whatever the number of times the product it comes from
    had been reused.

*   **Trade and cycles**: traded new plastics and sorted waste have no
    cycle of their own. Net imports of new plastics are given the same
    cycle distribution (x) as the domestic material, and imported sorted
    waste the same cycle distribution as the domestic sorted waste.
    Recyclates imported to meet the recycled content when there are no
    domestic recyclates are put in cycle x = 1.

*   **Recyclate surplus or deficit**: domestic recyclates are used first to
    meet the recycled content (RecyclateShare). The difference leaves or
    enters the system through *Recyclates to/from outside the system*
    (F_1_0_Recyclate), positive for a surplus, negative for imports.

*   **Final demand and reuse** (final-demand-driven mode): reused products
    replace new products of the same mechanical recycling cycle (x). In the
    first time step, the final demand is met entirely with primary
    plastics. If no recyclates reach the polymer market in a time step,
    the recycled content of the final demand is not met (new plastics with
    x >= 1 are zero), and the inflow to the stock is lower than FinalDemand.
    If reused products exceed the part of the final demand of their cycle,
    new plastics become negative.

*   **Deprived volumes**: deprived volumes stay in the stock, in their own
    age cohort, and go through the lifetime distribution again in the next
    time steps (see process 4). They delay end-of-life flows but are not
    lost.

Known behaviour
------------------

*   **Mass balance of Reuse and Recyclate market**: flodym's mass balance
    check reports differences for the processes "Reuse" and "Recyclate
    market". These processes have no stock: what enters them in one time
    step leaves them in the next time step. No mass is lost, except what
    enters them in the last time step of the model, which has no next
    time step to go to.
