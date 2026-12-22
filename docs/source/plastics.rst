******************************
Plastics
******************************

.. note::

   This page describes the standard plastics sub-module. The plastics
   sub-module also has a circular mode (``circular: True`` in the config),
   which tracks reuse and mechanical recycling cycles, see
   :doc:`plastics_circular`.

Design
========================

The plastics sub-module is a multi-regional dynamic
Material Flow Analysis (MFA) of polymers. 
It is built as a succession of *processes* connected by *flows*
of polymers, either fresh, embedded in products, or mixed in wastes.
What happens in each process to each flow is driven by exogenous
*parameters* such as product lifetimes and waste collection rates set by
the user to construct a scenario. The figure below presents a simplified view of this model
design.

.. figure:: img/edm-s_plasticks_simple.png
   :class: without-border
   :alt: Simplified diagram for the plastics sub-module

   Simplified diagram for the plastics sub-module

In reality, the model includes a larger number of processes and flows, 
represented in the following flow diagram (see Figure below). The
code implements this design using `flodym`_, an adaptation of the `ODYM`_
framework. Some general-level explanation are in order:

.. _flodym: https://github.com/pik-piam/flodym
.. _ODYM: https://github.com/IndEcol/ODYM


*   If a flow or parameter is indexed with e.g. (r,t,c,s,p,e) it means
    that the model expects values for this flow or parameter for each
    combination of regions (r), years (t), age cohorts (c), use sectors
    (s), polymers (p), and elements (e). Index combinations for which
    input data is not provided receive zero as default value or in some
    cases may be filled out through interpolation.

*   The term \"polymers\" in the diagram refers to polymers that have not
    yet been actually processed into finished products. The term
    \"plastics\" refers to goods containing plastics such as packaging,
    cars, etc. The model does not quantify, for example, how many cars
    are produced, but how many tonnes of plastics, differentiated by
    type of polymer, are contained in the cars produced.

*   The index (e) allows us to track individual elements in the plastic
    product flows. In addition to the total mass of plastic product
    flows (e = All), the carbon content (e = C) and the contamination of
    a polymer flow by nitrogen from biopolymers (e = N), for example,
    could be quantified and tracked. *Note that this possibility does
    exist but is not currently used*.

.. _plastics-full-diagram:

.. figure:: img/edm-s_model_structure_diagram.png
   :class: without-border
   :width: 750px
   :alt: Full diagram for the plastics sub-module

   Full diagram for the plastics sub-module


Configuration
========================

The following items of the config file are relevant for the standard
plastics sub-module.

``customization: circular``
    ``False`` (the default) selects the standard plastics sub-module
    described on this page. ``True`` selects the circular mode, see
    :doc:`plastics_circular`.

``customization: model_driven``
    Selects the exogenous driver of the model:

    *   ``production`` (the default): the parameter ``DomesticDemand``
        gives the demand of the domestic processing industries for
        polymers. The flows are calculated downstream from the polymer
        market. This is the approach presented in `Processes`_.

    *   ``final_demand``: the parameter ``FinalDemand`` gives the new
        plastics entering the end use stock. The flows upstream of the
        stock (plastics market, plastics manufacturing, polymer market) are
        calculated backwards. In this mode, the imports and exports of new
        plastics are only given as absolute values (ImportNew, ExportNew):
        the rates ImportRateNew and ExportRateNew are not used.

    *   ``final_demand_with_start_value_and_growth_rate``: as
        ``final_demand``, but the final demand is built during the run
        from its value in the first year (parameter ``start_value``) and
        its growth rate per year (parameter ``growth_rate``):

        .. code-block:: text

            FinalDemand[t_start] = start_value[t_start]
            FinalDemand[t]       = FinalDemand[t-1] * (1 + growth_rate[t])

``customization: lifetime_model_name``
    The lifetime model of the end use stock: ``'NormalLifetime'``,
    ``'FoldedNormalLifetime'`` or ``'LogNormalLifetime'``. The standard
    deviation is 30% of the mean lifetime (see process 4).
    ``'FixedLifetime'`` and ``'WeibullLifetime'`` are not supported.

``customization: end_use_sectors``
    Selects the file ``end_use_sectors_<end_use_sectors>.csv`` defining
    the sectors (s), e.g. ``MainSectors``. The default is ``all``.

``customization: waste_not_for_recycling``
    List of the waste categories (w) that are not recycled (see process 6),
    e.g. ``['Landfill', 'Incineration']``. If empty, all waste categories
    go to recycling.

``variant``
    Optional. For each parameter, the file ``<Parameter>_<variant>.csv``
    is used if it exists in ``input/datasets``, otherwise
    ``<Parameter>.csv``. For example, with ``variant: 'R3'`` the model reads
    ``FinalDemand_R3.csv`` and ``Lifetime.csv``. Results are saved in
    ``data/<scenario>_plastics/output_<variant>`` (or ``output`` if no
    variant is given), unless ``output_path`` is set in the config.

Time steps
    The time steps are the items of ``time_in_years.csv``. Flows are
    annual rates (e.g. tonnes per year) and the stock is a mass (e.g.
    tonnes). The file ``age_cohorts.csv`` must contain the same items as
    ``time_in_years.csv``.


Indices
========================

The following table presents the dimensions indexing the parameters and variables (stock and flows)
of the MFA model for plastics.

.. csv-table::
    :header-rows: 1
    :file: tables/indices_plastics.csv

Parameters
========================

The following table presents the data structure and signification of all
input parameters expected by the MFA model for plastics.

.. csv-table::
    :header-rows: 1
    :file: tables/parameters_plastics.csv

Variables
========================

The following table presents the flows and the stock calculated by the
model, with their names in the code. These names are the ones to use
in the config file to export selected flows (``csv_selected_flows``) or
stocks (``csv_selected_stocks``).

.. csv-table::
    :header-rows: 1
    :file: tables/variables_plastics.csv

Processes
========================

The following presents the equations governing each of the processes
in :ref:`plastics-full-diagram`. For each process we provide a short
description in plain English, an explanation of the exogenous parameters
and model variables, and an algebraic formulation of the equations
governing the process. For the parameters and variables we can use both
common names as in the diagram and code names as in the algebraic
formulation.

.. note::

   | We present here the *production-driven* approach used to calibrate the model with historical data and to build the baseline scenario. In that setting the first flow on the left of the :ref:`plastics-full-diagram` (demand for polymers from the domestic processing industries) is an *exogenous parameter*. The consumption flow between the  processes "Plastics market" and "End use sectors" is a *model variable*.
   | Not detailed here but trivial to derive from the production-driven approach is the *consumption-driven* approach. In that case the consumption flow (new plastics in goods entering the use sector stock) is an *exogenous parameter*. The flows left  of it in the :ref:`plastics-full-diagram` are then calculated backwards. The domestic converter demand for polymers products is a *model variable*.
   | Both approaches have their own merits depending on the research question and data availability.

Process (1) "Polymer market"
--------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Demand for polymers from the domestic processing industries is satisfied
with either "fresh" polymers (from primary raw materials or from
chemical recycling) or recyclates (secondary polymers or granulates from
mechanical recycling).

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The main exogenous driver for the model is the exogenous flow *Domestic
demand for polymers* (P1_DomesticDemand). The model expects demand by
region, sector, and polymer in million tons. Ideally statistical data
could be used for historical demand and extrapolated into the future
based on scenario assumptions. In our case, however, we rely on
converting economic data (GVA of sectors) into demand for polymers in
unit of mass before feeding this data into the model. For that purpose,
we use a multi-variable regression function calculated outside the model
in Excel. The parameter *Recyclate shares* (P1_RecyclateShare)
exogenously sets the ratio between "fresh" polymers and recyclates in
satisfying polymer demand.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The flow Primary polymers (F_1\_2_Primary) is the fraction of *Domestic
demand for polymers* (P1_DomesticDemand) satisfied with "fresh" polymers
while the *Recyclates* (F_1\_2_Recyclate) flow is the fraction satisfied
with granulates of secondary material from mechanical recycling.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    F_1_2_Recyclate = P1_DomesticDemand * P1_RecyclateShare

    F_1_2_Primary = P1_DomesticDemand - F_1_2_Recyclate

Process (2) "Plastics manufacturing"
---------------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Polymers (fresh or recyclates) are formed into either stand-alone
plastic products (e.g. packaging) or plastic parts for other products
(e.g. car parts). Plastics goods or goods containing plastics are also
imported and exported.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The exogenous flows *Absolute import new plastics* (P2_ImportNew) and
*Absolute export new plastics* (P2_ExportNew) allow for absolute import
and export of new products containing plastics. The parameters *Import
rate new plastics* (P2_ImportRateNew) and *Export rate new plastics*
(P2_ExportRateNew) also allow for import and export of new products
containing plastics, calculated as a rate applied to *Domestic demand
for polymers* (P1_DomesticDemand).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The endogenous flows *Import new plastics* (F_0\_2_ImportNew) and
*Export new plastics* (F_2\_0_ExportNew) represent total import and
export, respectively, calculated as the sum of the absolute flows
provided exogenously and the import and export calculated using
exogenously provided rates. The variable *New plastics*
(F_2\_3_NewPlastics) is the net result of the mass balance between the
flows *Primary polymers* (F_1\_2_Primary), *Recyclates*
(F_1\_2_Recyclate), *Import new plastics* (F_0\_2_ImportNew), and
*Export new plastics* (F_2\_0_ExportNew).

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # Internal variable for input flow to process 2
    InputManufacturing_1_2 = F_1_2_Primary + F_1_2_Recyclate

    # Import and export
    F_0_2_ImportNew = P2_Plastics_ImportNew + (InputManufacturing_1_2 * P2_ImportRateNew)
    F_2_0_ExportNew = P2_Plastics_ExportNew + (InputManufacturing_1_2 * P2_ExportRateNew)

    # Sum over all import and export regions to calculate net imports, saved in internal variable
    ImportNew_0_2 = sum[ F_0_2_ImportNew[rr,r] for rr in regions ]
    ExportNew_2_0 = sum[ F_2_0_ExportNew[r,rr] for rr in regions ]
    NetImportNew_0_2 = ImportNew_0_2 - ExportNew_2_0

    # Mass balance equation
    F_2_3_NewPlastics = F_1_2_Primary + F_1_2_Recyclate + NetImportNew_0_2

Process (3) "Plastics market"
--------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This process allows the user to run the model at a different
geographical resolution for the demand side (processes 1 and 2) and
stock and waste generation side (processes 4 to 8). For example the
demand and import/export of polymers and plastic products could be
provided at the EU level while the stocks and recycling potentials from
plastic waste generation could be obtained at the EU member level, all
in the same model run.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter Market share (P3_MarketShare) defines the share of a
(smaller) region in a (larger) region's new plastics final demand
(F_2\_3_NewPlastics).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The variable New plastics (F_3\_4_NewPlastics) is the New plastics
(F_2\_3_NewPlastics) of the previous process distributed to more regions
according to their market shares.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    F_3_4_NewPlastics = F_2_3_NewPlastics * P3_MarketShare

Process (4) "End use sectors"
-------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Plastic containing products of each considered age cohort reside in the
stocks associated with end use sectors until they leave the stock, that
is until they reach the end of their technical lifetime. New products
enter the stock every year, while end-of-life products leave it as waste.
The stock is tracked by age cohort (c): the cohort of a product is the
year in which it entered the stock.

The stock is computed year by year, cohort by cohort: each year, each
cohort loses the share given by the lifetime distribution for its age.
A share of the outflow (the *deprived volumes*) is not reachable for
waste collection, e.g. products stored in a basement or a drawer.
Deprived volumes stay in the stock, in their own age cohort, and go
through the lifetime distribution again in the next years. They delay
end-of-life flows but are not lost.

The model also defines flows for the import and export of used goods
(F_0_4_ImportUsed and F_4_0_ExportUsed), and loads the corresponding
parameters, but these flows are not computed yet: they are always zero.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Lifetime* (P4_Lifetime) is the mean lifetime of the
products in years, by region, use sector and polymer. The lifetime model
is set in the config file (``lifetime_model_name``) and must have a
standard deviation: ``NormalLifetime``, ``FoldedNormalLifetime`` or
``LogNormalLifetime``. The standard deviation is 30% of the mean
lifetime. ``FixedLifetime`` and ``WeibullLifetime`` are not supported.
The parameters Lifetime_c (lifetime varying by age cohort) and
Lifetime_t (lifetime varying by year) are loaded but not used.

The parameter *Deprived rate* (P4_DeprivedRate) is the share of the
stock outflow that is not reachable for waste collection and stays in
the stock.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The inflow to the stock is the variable *New plastics*
(F_3_4_NewPlastics) of process 3. The *End use stock* (S_4) is the mass
of plastics in use, also available by age cohort. The flow *EOL
plastics* (F_4_5_EOLPlastics) is the outflow of the stock by age cohort,
net of deprived volumes.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # sf[t,c]: survival factor, share of cohort c still in stock in year t (from the lifetime model)
    # dt[t]: length of time step t in years (1 for yearly time steps)

    # Mass leaving each older cohort c < t, before deprivation
    LeavingShare[c] = (sf[t-1,c] - sf[t,c]) / sf[t-1,c]      (1 if sf[t-1,c] = 0)
    Outflow[c] = S_4_by_cohort[t-1, c] * LeavingShare[c]
    # Mass leaving the new cohort c = t in its first year
    Outflow[t] = F_3_4_NewPlastics[t] * dt[t] * (1 - sf[t,t])

    # Deprived volumes stay in the stock
    OutflowNet[c] = Outflow[c] * (1 - P4_DeprivedRate)
    S_4_by_cohort[t, c] = S_4_by_cohort[t-1, c] - OutflowNet[c]      for c < t
    S_4_by_cohort[t, t] = F_3_4_NewPlastics[t] * dt[t] - OutflowNet[t]
    S_4[t] = sum[ S_4_by_cohort[t, c] for c in age-cohorts ]

    # EOL plastics by age cohort, as annual rate
    F_4_5_EOLPlastics[t, c] = OutflowNet[c] / dt[t]

Without deprived volumes, these equations give the same results as the
inflow-driven stock model of flodym.

Process (5) "Waste collection"
----------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The *EOL plastics* flow exiting the stock (see previous section) goes
through two processing steps in process 5:

1.  Collection: some share of this flow is collected while the rest
    exits the system as littering or dissipative losses.

2.  Utilisation: of this collected EOL plastics another share is sent to
    further sorting while the remainder goes through whatever is the
    domestic default waste unsorted treatment. For example, in Germany
    the former flow sent to sorting would cover the "gelbe Tonne",
    "Pfandsystem", shredder light fraction, and demolition waste, while
    the latter would be the "schwarze Tonne" sent to the municipal waste
    incinerator with energy recovery (in other country the default
    treatment may be incineration without energy recovery or landfill,
    or a combination of different routes).

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Collection rates* (P5_EoLCollectionRate) describes which
share of the flow EOL plastics (F_4\_5_EOLPlastics) is collected. The
parameter *Utilisation rates* (P5_EoLUtilisationRate) describes which
share of the collected waste is sent to further sorting.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The flow *Recovered EOL plastics* (F_5\_6_RecoveredEOL) represents the
share of the flow *EOL plastics* (F_4\_5_EOLPlastics) that is collected
and sent to further sorting. The flow *Littering* (F_5\_0_Littering) is
not collected in the first place and irremediably lost. The flow
*Default unsorted waste treatment* (F_5\_0_DefaultTreatment) is the
share of collected waste not sent to further sorting.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # "Collection"
    Collected_F_4_5 = F_4_5_EOLPlastics * P5_EoLCollectionRate

    # "Utilisation"
    Utilised_F_4_5 = Collected_F_4_5 * P5_EoLUtilisationRate

    # Mass balance equation
    F_5_6_RecoveredEOL = Utilised_F_4_5
    F_5_0_Littering = F_4_5_EOLPlastics - Collected_F_4_5
    F_5_0_DefaultTreatment = Collected_F_4_5 - Utilised_F_4_5

Process (6) "Waste sorting"
-----------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

*Recovered EOL plastics* (F_5\_6_RecoveredEOL) is domestically sorted
into waste fractions defined by the user depending on the expected EOL
material's quality. The user can define as many waste categories as she
wants (data availability is often the limiting factor). The model
differentiates between categories destined to further recycling
(mechanical or chemical) from those categories that will not be recycled
(could be incinerated with or without energy recovery or landfilled).
For example, a share of packaging waste may be sorted in such a way that
it is suitable for mechanical recycling, while another share ends up as
refuse derived fuel, which is "not for recycling".

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Sorting rates* (P6_SortingRates) describes the shares of
collected waste flowing to waste categories defined by the user. Some of
these waste categories are not suitable for recycling and those should
be listed in the config file in the section "Model flow control" under
the item "Waste_Types_Not_For Recycling".

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The output flow *Sorted EOL plastics* (F_6\_7_SortedEOL) represents how
much of each polymer from each sector ends up in each of those waste
categories belonging to the "recycling fraction". The *Not for
recycling* (F_6\_0_NotForRecycling) flow shows how much of each polymer
from each sector ends up in those waste categories that cannot be
mechanically or chemically recycled.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # All sorted waste
    SortedWaste = F_5_6_RecoveredEOL * P6_SortingRates

    # Splitting sorted waste in "for recycling" and "not for recycling"
    for w in waste categories:
        if w in Waste_Types_Not_For Recycling (defined in config):
            F_6_7_SortedEOL[w] = 0
            F_6_0_NotForRecycling[w] = SortedWaste[w]
        else:
            F_6_7_SortedEOL[w] = SortedWaste[w]
            F_6_0_NotForRecycling[w] = 0

Process (7) "Sorted waste market"
-------------------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A region with a mechanical recycling industry may import suitable sorted
waste, which in turn is exported from another region. Refuse derived
fuels may also be traded between regions where one collects and sorts
waste and the other has cement plants. This process 7 allows to model
these flows.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameters *Import rate sorted waste* (P7_ImportRateSortedWaste) and
*Export rate sorted waste* (P7_ExportRateSortedWaste) represent which
waste categories are imported and exported, respectively. The absolute
import flow is calculated as a rate applied to the total domestic sorted
waste flow. The absolute export flow is calculated as a rate applied to
the total domestic sorted waste flow + import.

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The variables *Import sorted plastic waste* (P7_ImportRateSortedWaste)
and *Export sorted plastic waste* (P7_ExportRateSortedWaste) represent
the absolute import and export flows, respectively of sorted waste
calculated from the rates provided as parameters. The next *Sorted EOL
plastics* (F_7\_0_SortedEOL) variable represents the flow of domestic
sorted waste augmented or reduced by the net imports of sorted waste.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # Sum up all age-cohorts and waste categories to get total domestic sorted waste
    SortedEOL_agg = sum[ F_6_7_SortedEOL[c,w] for all c in age-cohorts and w in waste types ]

    # Import
    F_0_7_ImportSorted = SortedEOL_agg * P7_ImportRateSortedWaste

    # Domestic sorted waste + import
    SortedEOL_F_7_8 = sum[ F_6_7_SortedEOL[c] for c in age-cohorts ]
                      + sum[ F_0_7_ImportSorted[rr,r] for rr in regions ]

    # Export
    F_7_0_ExportSorted = SortedEOL_F_7_8 * P7_ExportRateSortedWaste

    # Net domestic flow of sorted waste
    F_7_8_SortedEOL = SortedEOL_F_7_8 - sum[ F_7_0_ExportSorted[r,rr] for rr in regions ]

Process (8) "Recycling"
------------------------

Short description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Recycling, be it mechanical or chemical, transforms sorted waste
fractions into secondary raw materials, with some losses.

Exogenous parameters
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The parameter *Recycling conversion rates* (P8_RecyclingConversionRate)
represents the share of each sorted waste type recycled to each type of
secondary material. For example, sorted waste for mechanical recycling
could be recycled into one type of secondary materials (granulates) with
a yield given by the Recycling conversion rate. Sorted waste for
pyrolysis, on the other hand, could be transformed into several flows of
secondary materials (e.g. pyrolysis oil, gas, and solid residue).

Model variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The variable *Processed EOL plastics* (F_8\_0_ProcessedEOL) flow
encompasses the secondary materials (defined by the user) that can
either directly replace primary polymers (granulates from mechanical
recycling) and monomers (from solvolysis) or replace fossil feedstock
(e.g. pyrolysis oil in a steam cracker). The variable *Recycling losses*
(F_8\_0_Losses) encompasses the losses of the recycling process that may
not be used elsewhere.

Algebraic formulation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: text

    # Recycled flow
    F_8_0_ProcessedEOL = F_7_8_SortedEOL * P8_RecyclingConversionRate

    # Aggregate sorted waste over all sectors and waste types
    Sorted_F_7_8 = sum[ F_7_8_SortedEOL[s,w] for s in sectors and w in waste types ]

    # Aggregate recycled plastics over all secondary materials
    Recycled_F_8_0 = sum[ F_8_0_ProcessedEOL[m] for m in secondary materials ]

    # Losses from mass balance
    F_8_0_Losses = Sorted_F_7_8 - Recycled_F_8_0


Outputs and export
========================

The export of results is set in the config file:

*   ``do_export: csv: True`` exports all flows and stocks.

*   ``selected_export: selected_flows: True`` exports only the flows listed
    in ``csv_selected_flows``, with the names given in `Variables`_,
    summed over the age cohorts. For example:

    .. code-block:: yaml

        csv_selected_flows:
          - 'sysenv => Polymer market'
          - 'Polymer market => PRIMARY Plastics manufacturing'
          - 'Polymer market => SECONDARY Plastics manufacturing'
          - 'Plastics manufacturing => Plastics market'
          - 'Plastics market => End use stock'
          - 'Waste collection => Waste sorting'
          - 'Waste sorting => Sorted waste market'
          - 'Recycling => RECYCLATE sysenv'
          - 'Recycling => LOSSES sysenv'

*   ``selected_export: slice_stocks: True`` exports the stocks listed in
    ``csv_selected_stocks`` (``'End use stock'``) for the time steps listed
    in ``csv_slice_stocks``, both in total and by age cohort. The stock by
    age cohort includes the deprived volumes.

*   ``do_export: params: True`` exports all parameters after interpolation.

The results are written to the folder given by ``output_path`` (see
`Configuration`_): flows in ``export/flows/``, stocks in
``export/stocks/`` and parameters in ``parameters/``.


Requirements, assumptions and known behaviour
===============================================

Requirements on the input data and config
--------------------------------------------

*   **Lifetime model**: ``lifetime_model_name`` must be
    ``'NormalLifetime'``, ``'FoldedNormalLifetime'`` or
    ``'LogNormalLifetime'``. The model always passes a standard deviation
    (30% of the mean lifetime) to the lifetime model, so
    ``'FixedLifetime'``, which takes no standard deviation, stops the model
    with an error. ``'WeibullLifetime'``, which needs a shape and a scale
    parameter, is not supported either (yet).

*   **Lifetime for every region, sector and polymer**: a combination of
    region, sector and polymer with no value in ``Lifetime.csv`` has a
    lifetime of zero. Its stock and all the flows downstream of the stock
    are then NaN.

*   **Waste categories**: the items of ``waste_not_for_recycling`` must be
    items of ``waste_categories.csv``, otherwise the model stops with an
    error.

*   **Sorting rates**: for each region, year, sector and polymer, the
    sorting rates (SortingRate) should sum to 1 over the waste categories.
    Otherwise, part of the utilised waste is not sorted into any category
    and leaves the system without being reported in any flow.

*   **Time and age cohorts**: ``age_cohorts.csv`` must contain the same
    items as ``time_in_years.csv``, in increasing order.

*   **Start value and growth rate**
    (``final_demand_with_start_value_and_growth_rate``): ``start_value``
    must have non-zero values in a single year, the same for all regions,
    sectors and polymers. The time steps must be whole years, one year
    apart.

Assumptions
--------------

*   **Interpolation**: the parameters ImportRateNew,
    ExportRateNew, MarketShare, RecyclateShare, EoLCollectionRate,
    EoLUtilisationRate, DeprivedRate, SortingRate, ImportRateSortedWaste,
    ExportRateSortedWaste and RecyclingConversionRate are interpolated
    linearly over time, between the first and last years with a non-zero
    value. Zeros in between are overwritten by the interpolation. Values
    before the first and after the last non-zero year are not
    extrapolated and stay zero. DomesticDemand, FinalDemand, ImportNew,
    ExportNew and Lifetime are not interpolated and must be provided for
    every year.

*   **Trade of new plastics**: in the production-driven mode, imports and
    exports of new plastics are the sum of absolute values (ImportNew,
    ExportNew) and of rates applied to the domestic input to manufacturing
    (ImportRateNew, ExportRateNew). Either part can be zero. In the
    final-demand-driven modes, only the absolute values are used.

*   **Deprived volumes**: deprived volumes stay in the stock, in their own
    age cohort, and go through the lifetime distribution again in the next
    time steps (see process 4). They delay end-of-life flows but are not
    lost.

Known behaviour
------------------

*   **Negative flows in the final-demand-driven modes**: the domestic input
    to manufacturing is calculated as the new plastics leaving
    manufacturing minus the net imports. If the net imports (ImportNew
    minus ExportNew) exceed the final demand, the domestic demand for
    polymers becomes negative.
