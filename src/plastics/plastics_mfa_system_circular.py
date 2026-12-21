import flodym as fd
import numpy as np
import logging


class CircularPlasticsMFASystem(fd.MFASystem):

    def compute(self):
        """
        Perform all computations for the MFA system in sequence.
        """
        if not self.cfg.customization.prodcom:
            self.interpolate_parameters()
        if self.cfg.customization.model_driven == 'production':
            self.compute_circular_mfa(production_driven=True)
        elif self.cfg.customization.model_driven == 'final_demand':
            self.compute_circular_mfa()
        elif self.cfg.customization.model_driven == 'final_demand_with_start_value_and_growth_rate':
            self.compute_circular_mfa(with_start_value_and_growth_rate=True)
        else:
            raise ValueError(f"Config item model_driven has invalid value: {self.cfg.model_driven}. Choose 'production', 'final_demand', or 'final_demand_with_start_value_and_growth_rate'.")
        # self.compute_stock()
        # self.compute_outflows()


    @staticmethod
    def _safe_share(numerator: fd.FlodymArray, denominator: fd.FlodymArray) -> fd.FlodymArray:
        """
        Divide two FlodymArrays (result over the union of their dimensions), returning 0 where the denominator is 0.
        """
        dims_out = numerator.dims.union_with(denominator.dims)
        num = numerator.cast_values_to(dims_out)
        den = denominator.cast_values_to(dims_out)
        values = np.divide(num, den, out=np.zeros_like(num, dtype=float), where=(den != 0))
        return fd.FlodymArray(dims=dims_out, values=values)

    def _prepare_interpolate(self, array): 
        try:
            xp=np.nonzero(array)[0].tolist()
            xp.sort()
            x=list(range(min(xp),max(xp)+1))
            return xp, x
        except ValueError:
            return None, None

    def interpolate_parameters(self):
        """
        Interpolate parameters to the model time step.
        """
        
        logging.info("mfa_system - interpolate_parameters")

        # Abbreviation for better readability
        prm = self.parameters
        Nr = len(self.dims["r"].items)
        Ns = len(self.dims["s"].items)
        Np = len(self.dims["p"].items)
        Nw = len(self.dims["w"].items)
        Nm = len(self.dims["m"].items)
        Nz = len(self.dims["z"].items)

        # DOMESTIC DEMAND, IMPORT NEW (absolute), EXPORT NEW (absolute)
        # Index: rtspe
        # These data should already be provided for each year.
        # Note that for import and export another variant is possible using import rates, and those are interpolated below.

        # ImportRateNew, ExportRateNew, MarketShare
        # Index: rrtsp

        for param in ['MarketShare']:#['ImportRateNew', 'ExportRateNew', 'MarketShare']:
            
            logging.info('Interpolating parameter ' + param)
            for r in np.arange(0,Nr):
                for rr in np.arange(0,Nr):
                    for s in np.arange(0,Ns):
                        for p in np.arange(0,Np):

                            xp,x = self._prepare_interpolate(prm[param].values[r,rr,:,s,p])                    
                            if xp is not None:
                                fp = prm[param].values[r,rr,xp,s,p]
                                yp = np.interp(x, xp, fp)
                                prm[param].values[r,rr,x,s,p] = yp

        # ImportUsed, ExportUsed, ImportRateUsed, ExportRateUsed
        # Index: rrtcsp

        # => Cannot be interpolated
                        
        # RecyclateShare, EoLCollectionRate, EoLUtilisationRate, DeprivedRate
        # Index: rtsp

        for param in ['RecyclateShare', 'EoLCollectionRate', 'EoLUtilisationRate', 'DeprivedRate', 
                      'ReuseRate', 'MaxReuseCycles', 'MaxMechanicalRecyclingCycles']:

            logging.info('Interpolating parameter ' + param)

            for r in np.arange(0,Nr):
                for s in np.arange(0,Ns):
                    for p in np.arange(0,Np):

                        xp,x = self._prepare_interpolate(prm[param].values[r,:,s,p])                    
                        if xp is not None:
                            fp = prm[param].values[r,xp,s,p]
                            yp = np.interp(x, xp, fp)
                            prm[param].values[r,x,s,p] = yp

        # SortingRate
        # Index: rtspw
        logging.info('Interpolating parameter SortingRate')
        for r in np.arange(0,Nr):
            for s in np.arange(0,Ns):
                for p in np.arange(0,Np):
                    for w in np.arange(0,Nw):

                        xp,x = self._prepare_interpolate(prm['SortingRate'].values[r,:,s,p,w])
                        if xp is not None:
                            fp = prm['SortingRate'].values[r,xp,s,p,w]
                            yp = np.interp(x, xp, fp)
                            prm['SortingRate'].values[r,x,s,p,w] = yp

        # ImportRateSorted, ExportRateSorted
        # index: rrtspw

        for param in ['ImportRateSortedWaste', 'ExportRateSortedWaste']:
            
            logging.info('Interpolating parameter ' + param)

            for r in np.arange(0,Nr):
                for rr in np.arange(0,Nr):
                    for s in np.arange(0,Ns):
                        for p in np.arange(0,Np):
                            for w in np.arange(0,Nw):

                                xp,x = self._prepare_interpolate(prm[param].values[r,rr,:,s,p,w])                    
                                if xp is not None:
                                    fp = prm[param].values[r,rr,xp,s,p,w]
                                    yp = np.interp(x, xp, fp)
                                    prm[param].values[r,rr,x,s,p,w] = yp
                            
        # RecyclingLossRate
        # Index: rtpw
        logging.info('Interpolating parameter RecyclingLossRate')
        for r in np.arange(0,Nr):
            for s in np.arange(0,Ns):
                for p in np.arange(0,Np):
                    for w in np.arange(0,Nw):
                        for m in np.arange(0,Nm):

                            xp,x = self._prepare_interpolate(prm['RecyclingConversionRate'].values[r,:,s,p,w,m])
                            if xp is not None:
                                fp = prm['RecyclingConversionRate'].values[r,xp,s,p,w,m]
                                yp = np.interp(x, xp, fp)
                                prm['RecyclingConversionRate'].values[r,x,s,p,w,m] = yp

        logging.info('Those parameters were not interpolated (i.e. must be provided in full):\n \
                        DomesticDemand, ImportNew, ExportNew, ImportUsed, ExportUsed, ImportRateUsed, ExportRateUsed')


    def _extrapolate_parameter_start_value_and_growth_rate(self, start_value: fd.FlodymArray, growth_rate: fd.FlodymArray):
        """
        Extrapolate a parameter based on its start value and growth rate.
        The parameter is assumed to be defined as:
        parameter[1] = start_value[0] * growth_rate[1]
        parameter[t+1] = parameter[t-1] * growth_rate[t]
        where start_value is the initial value at the beginning of the time series,
        and growth_rate is a multiplicative growth factor over time.

        WARNING: this function is *not* generic and only works for the specific case of FinalDemand extrapolation
        (or other parameters with same dimensions).
        """
        # Identify the start year and max extrapolation year
        df_start_value = start_value.to_df(index=False)
        df_start_value = df_start_value.loc[df_start_value['value']!=0, :] # Only the start year has non-zero values
        df_start_value.rename(columns={'value': 'start_value'}, inplace=True)
        start_year = df_start_value['time'].iloc[0]
        
        df_growth_rate = growth_rate.to_df(index=False)
        df_growth_rate.rename(columns={'value': 'growth_rate'}, inplace=True)
        max_year = df_growth_rate['time'].max()

        # Extrapolate start_value with growth_rate over time
        df_combined = df_growth_rate.merge(df_start_value, on=['region','time','sector','polymer','element'], how='outer')
        df_combined['value'] = 0.0
        df_combined['growth_rate'] = 1 + df_combined['growth_rate']

        for year in range(start_year, max_year + 1):
            mask = (df_combined['time'] == year)
            if year == start_year:
                df_combined.loc[mask, 'value'] = df_combined.loc[mask, 'start_value']
            else:
                prev_year_mask = (df_combined['time'] == year - 1)
                df_combined.loc[mask, 'value'] = df_combined.loc[prev_year_mask, 'value'].values * df_combined.loc[mask, 'growth_rate'].values

        df_combined = df_combined[['region','time','sector','polymer','element','value']]
        parameter = fd.FlodymArray.from_df(dims=start_value.dims, df=df_combined, allow_missing_values=True)

        return parameter


    def _shift_cycles(self, t, t_prev):
        """
        Flows leaving reuse and mechanical recycling in the previous time step (t_prev) re-enter the system
        in time step t, with their cycle counter incremented by one.
        """
        flw = self.flows
        Nx = len(self.dims["x"].items)
        Nz = len(self.dims["z"].items)

        # Reused plastics, z>0
        # Increment cycle counter for reused plastics
        # Note: for x>MaxReuseCycles, the ReuseRate is set to 0, so "Waste collection => Reuse" is 0.
        #for z in range(len(self.dims["z"].items) - 1):
        for z in np.arange(0,Nz-1):
            flw["Reuse => End use stock"][{'t': t, 'z': z+1}] = flw["Waste collection => Reuse"][{'t': t_prev, 'z': z}]
        flw["Reuse => End use stock"][{'t': t, 'z': 0}] = 0


        # Mechanically recycled plastics x>0
        # Increment cycle counter for mechanically recycled plastics
        # Note: for x>MaxMechanicalRecyclingCycles, the RecyclingConversionRate is set to 0, so "Recycling => Polymer market" is 0.
        #for x in range(len(self.dims["x"].items) - 1):
        for x in np.arange(0,Nx-1):
            flw["Recyclate market => Polymer market"][{'t': t, 'x': x+1}] = flw["Recycling => Recyclate market"][{'t': t_prev, 'x': x}]
        flw["Recyclate market => Polymer market"][{'t': t, 'x': 0}] = 0


    def _compute_demand_side_final_demand_driven(self, t, t_prev, aux, with_start_value_and_growth_rate: bool = False):
        """
        Final-demand-driven: compute the flows from final demand (new plastics entering the stock)
        upstream to the polymer market, for time step t.
        """
        prm = self.parameters
        flw = self.flows
        Nx = len(self.dims["x"].items)

        ### FINAL DEMAND

        if t == min(self.dims["t"].items): # i.e. first year of the model
            # Initial FinalDemand is assumed to be in first reuse cycle (i.e. not yet reused)
            # F_3_4_NewPlastics
            if with_start_value_and_growth_rate:
                # Total final demand
                if "FinalDemand" not in prm:
                    self.parameters["FinalDemand"] = self.get_new_array(dim_letters=("r","t","s","p","e"))
                    prm["FinalDemand"][{'t': t}] = prm["start_value"][{'t': t}]
            else:
                #logging.info("Using FinalDemand provided as exogenous parameter.")
                pass

            # In the first year, final demand is met entirely with new/recycled plastics, and there are no reused plastics from previous cycles yet.
            flw["Plastics market => End use stock"][{'t': t, 'x': 0, 'z': 0}] = prm["FinalDemand"][{'t': t}]
            flw["Reuse => End use stock"][{'t': t}] = 0

        else: # t > min_t
            # For subsequent years, the inflow to the stock is made of new plastics and reused plastics from previous cycles
            if with_start_value_and_growth_rate:
                # Total final demand 
                prm["FinalDemand"][{'t': t}] = prm["FinalDemand"][{'t': t_prev}] * (1 + prm["growth_rate"][{'t': t}])
            else:
                #logging.info("Using FinalDemand provided as exogenous parameter.")
                pass

            # Final demand
            # Assumption: final demand and imports have the same rate of recycled content and the same cycle distribution as "Recycling => Polymer market".
            # Assumption: reused materials replace first use material in the same recycled cycle (i.e. same x).
            for r in self.dims["r"].items:
                for s in self.dims["s"].items:
                    for p in self.dims["p"].items:
                        for e in self.dims["e"].items:

                            flw["Plastics market => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': 0, 'z': 0}] = (
                                prm["FinalDemand"][{'r': r, 't': t, 's': s, 'p': p}] * (1 - prm["RecyclateShare"][{'r': r, 't': t, 's': s, 'p': p}]) 
                                - flw["Reuse => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': 0}].sum_over(('z'))
                            )
                            # if flw["Plastics market => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': 0, 'z': 0}].values < 0:
                            #     flw["Plastics market => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': 0, 'z': 0}] = 0

                            for x in np.arange(1,Nx):
                                if flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}].sum_over('x').values != 0:
                                    ShareCycle = flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': x}] / flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}].sum_over('x')
                                    flw["Plastics market => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': x, 'z': 0}] = (
                                        prm["FinalDemand"][{'r': r, 't': t, 's': s, 'p': p}] 
                                        * prm["RecyclateShare"][{'r': r, 't': t, 's': s, 'p': p}] 
                                        * ShareCycle 
                                        - flw["Reuse => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': x}].sum_over(('z'))
                                    )
                                else:
                                    flw["Plastics market => End use stock"][{'r': r, 't': t, 's': s, 'p': p, 'e': e, 'x': x, 'z': 0}] = 0


        ### UPSTREAM FLOWS TO PRODUCTION (CONVERTER DEMAND) 
        # Compute flows from final consumption entering the stock upstream up to production (converter demand).

        # F_2_3_NewPlastics
        # Note: "Plastics market => End use stock" is indexed with "z" but only has z=0 for new plastics, so we eliminate this dimension here
        flw["Plastics manufacturing => Plastics market"].values = np.einsum('rtspexz,rRtsp->Rtspex',
                                                                        flw["Plastics market => End use stock"].values,
                                                                        prm["MarketShare"].values)

        ### PLASTICS MANUFACTURING
        #logging.info("mfa_system - PLASTICS MANUFACTURING")

        # Absolute import and export of new plastics provided exogenously, as in the non-circular final-demand-driven model.
        # Note: not implementing rate of import and export as in production_driven.
        # Summing over the trade partner (other_region) gives TOTAL imports to and exports from each region.
        flw["sysenv => Plastics manufacturing"][{'t': t}] = prm["ImportNew"][{'t': t}] # F_0_2_ImportNew
        flw["Plastics manufacturing => sysenv"][{'t': t}] = prm["ExportNew"][{'t': t}] # F_2_0_ExportNew
        aux["NetImport"][{'t': t}] = flw["sysenv => Plastics manufacturing"][{'t': t}] - flw["Plastics manufacturing => sysenv"][{'t': t}]

        # Domestic input to manufacturing = new plastics put on the market - net imports.
        # Assumption: net imports have the same cycle distribution (x) as the new plastics put on the market.
        # If no new plastics are put on the market, the net imports are attributed to cycle x=0.
        new_plastics = flw["Plastics manufacturing => Plastics market"][{'t': t}]
        new_plastics_total = new_plastics.sum_over('x')
        net_import = aux["NetImport"][{'t': t}]
        aux["DomesticInputManufacturing"][{'t': t}] = new_plastics - new_plastics * self._safe_share(net_import, new_plastics_total)
        unallocated_net_import = np.where(new_plastics_total.values == 0, net_import.values, 0)
        aux["DomesticInputManufacturing"][{'t': t, 'x': 0}] = aux["DomesticInputManufacturing"][{'t': t, 'x': 0}].values - unallocated_net_import

        ### POLYMER MARKET
        #logging.info("mfa_system - POLYMER MARKET")

        if t == min(self.dims["t"].items): # i.e. first year of the model

            flw["Polymer market => PRIMARY Plastics manufacturing"][{'t': t, 'x': 0}] = aux["DomesticInputManufacturing"][{'t': t}].sum_over('x') # F_1_2_Primary
            flw["Polymer market => SECONDARY Plastics manufacturing"][{'t': t}] = 0 # F_1_2_Recyclate

        else: # t > min_t

            # Primary vs. recycled content in the domestic input to manufacturing
            aux["PrimaryContent"][{'t': t}] = aux["DomesticInputManufacturing"][{'t': t, 'x': 0}]
            aux["RecycledContent"][{'t': t}] = aux["DomesticInputManufacturing"][{'t': t}].sum_over('x') - aux["PrimaryContent"][{'t': t}]

            # Primary polymers cover the converter demand not required to be met with recycled content
            flw["Polymer market => PRIMARY Plastics manufacturing"][{'t': t, 'x': 0}] = aux["PrimaryContent"][{'t': t}]

            for r in self.dims["r"].items:
                for s in self.dims["s"].items:
                    for p in self.dims["p"].items:
                        for e in self.dims["e"].items:

                            # RatioRecycledToRecyclate > 1
                            # means recycled content quotas exceed secondary production capacity 
                            # thus all mechanically recycled plastics are used domestically and the remaining demand for recycled content is imported ("Polymer market => RECYCLATE sysenv" < 0)

                            # RatioRecycledToRecyclate < 1
                            # means recycled content quotas can be met with domestic mechanically recycled plastics, 
                            # and the excess mechanically recycled plastics are exported ("Polymer market => RECYCLATE sysenv" > 0)

                            if flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}].sum_over('x').values != 0:
                                RatioRecycledToRecyclate = aux["RecycledContent"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}] / flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}].sum_over('x')
                            else:
                                RatioRecycledToRecyclate = 0
                            flw["Polymer market => SECONDARY Plastics manufacturing"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}] = flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}] * RatioRecycledToRecyclate
                            flw["Polymer market => RECYCLATE sysenv"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}] = flw["Recyclate market => Polymer market"][{'r': r, 't': t, 's': s, 'p': p, 'e': e}] * (1 - RatioRecycledToRecyclate)

        # Primary polymers enter the polymer market from outside the system,
        # while recyclates come from the recyclate market (F_0_1_Domestic).
        flw["sysenv => Polymer market"][{'t': t}] = flw["Polymer market => PRIMARY Plastics manufacturing"][{'t': t}]


    def _compute_demand_side_production_driven(self, t, aux):
        """
        Production-driven: compute the flows from the domestic demand for polymers (converter demand)
        downstream to the new plastics entering the stock, for time step t.
        """
        prm = self.parameters
        flw = self.flows
        Nx = len(self.dims["x"].items)

        ### POLYMER MARKET

        # DomesticDemand is the converter demand for polymers (primary polymers + recyclates), as in the non-circular production-driven model.
        # RecyclateShare sets the share of recyclates (recycled content) in this demand.
        aux["RecycledContent"][{'t': t}] = prm["DomesticDemand"][{'t': t}] * prm["RecyclateShare"][{'t': t}]
        aux["PrimaryContent"][{'t': t}] = prm["DomesticDemand"][{'t': t}] - aux["RecycledContent"][{'t': t}]

        # Primary polymers (x=0) enter the polymer market from outside the system (F_0_1_Domestic, F_1_2_Primary)
        flw["Polymer market => PRIMARY Plastics manufacturing"][{'t': t, 'x': 0}] = aux["PrimaryContent"][{'t': t}]
        flw["sysenv => Polymer market"][{'t': t}] = aux["PrimaryContent"][{'t': t}]

        # Recycled content is drawn from the domestic recyclates, keeping their cycle distribution (x), as in the final-demand-driven model:
        # surplus recyclates leave the system ("Polymer market => RECYCLATE sysenv" > 0),
        # missing recyclates are imported ("Polymer market => RECYCLATE sysenv" < 0).
        recyclates = flw["Recyclate market => Polymer market"][{'t': t}]
        recyclates_total = recyclates.sum_over('x')
        ratio_recycled_to_recyclate = self._safe_share(aux["RecycledContent"][{'t': t}], recyclates_total)
        secondary = recyclates * ratio_recycled_to_recyclate
        flw["Polymer market => SECONDARY Plastics manufacturing"][{'t': t}] = secondary # F_1_2_Recyclate
        flw["Polymer market => RECYCLATE sysenv"][{'t': t}] = recyclates - secondary
        # Without domestic recyclates, the recycled content is entirely imported, as recyclates of the first mechanical recycling cycle (x=1).
        unmet_recycled_content = np.where(recyclates_total.values == 0, aux["RecycledContent"][{'t': t}].values, 0)
        x_imported = min(1, Nx - 1)
        flw["Polymer market => SECONDARY Plastics manufacturing"][{'t': t, 'x': x_imported}] = (
            flw["Polymer market => SECONDARY Plastics manufacturing"][{'t': t, 'x': x_imported}].values + unmet_recycled_content
        )
        flw["Polymer market => RECYCLATE sysenv"][{'t': t, 'x': x_imported}] = (
            flw["Polymer market => RECYCLATE sysenv"][{'t': t, 'x': x_imported}].values - unmet_recycled_content
        )

        ### PLASTICS MANUFACTURING

        # Domestic input to manufacturing (primary + secondary)
        aux["DomesticInputManufacturing"][{'t': t}] = (flw["Polymer market => PRIMARY Plastics manufacturing"][{'t': t}]
                                                       + flw["Polymer market => SECONDARY Plastics manufacturing"][{'t': t}])
        domestic_input_total = aux["DomesticInputManufacturing"][{'t': t}].sum_over('x')

        # Imports and exports: absolute values and rates applying to the total domestic input, as in the non-circular production-driven model.
        # Summing over the trade partner (other_region) gives TOTAL imports to and exports from each region.
        flw["sysenv => Plastics manufacturing"][{'t': t}] = prm["ImportNew"][{'t': t}] + domestic_input_total * prm["ImportRateNew"][{'t': t}] # F_0_2_ImportNew
        flw["Plastics manufacturing => sysenv"][{'t': t}] = prm["ExportNew"][{'t': t}] + domestic_input_total * prm["ExportRateNew"][{'t': t}] # F_2_0_ExportNew
        aux["NetImport"][{'t': t}] = flw["sysenv => Plastics manufacturing"][{'t': t}] - flw["Plastics manufacturing => sysenv"][{'t': t}]

        # Mass balance: new plastics = domestic input + net imports.
        # Assumption: net imports have the same cycle distribution (x) as the domestic input to manufacturing.
        # If there is no domestic input, the net imports are attributed to cycle x=0.
        domestic_input = aux["DomesticInputManufacturing"][{'t': t}]
        net_import = aux["NetImport"][{'t': t}]
        flw["Plastics manufacturing => Plastics market"][{'t': t}] = domestic_input + domestic_input * self._safe_share(net_import, domestic_input_total) # F_2_3_NewPlastics
        unallocated_net_import = np.where(domestic_input_total.values == 0, net_import.values, 0)
        flw["Plastics manufacturing => Plastics market"][{'t': t, 'x': 0}] = (
            flw["Plastics manufacturing => Plastics market"][{'t': t, 'x': 0}].values + unallocated_net_import
        )

        ### PLASTICS MARKET

        # New plastics put on the market are distributed to regions according to their market shares,
        # and enter the stock in their first use (z=0) (F_3_4_NewPlastics).
        flw["Plastics market => End use stock"][{'t': t, 'z': 0}] = np.einsum('rspex,rRsp->Rspex',
                                                                          flw["Plastics manufacturing => Plastics market"][{'t': t}].values,
                                                                          prm["MarketShare"][{'t': t}].values)


    def _init_stock_by_cohort(self):
        """
        Prepare the step-by-step (cohort-by-cohort) computation of the End use stock, see _compute_stock_step.
        """
        stock = self.stocks["End use stock"]
        assert list(self.dims["t"].items) == sorted(self.dims["t"].items), "Time dimension items must be sorted."

        # Survival factors sf[t, c, r, s, p] from the lifetime model (lifetime depends on r, s, p only),
        # broadcast over the remaining stock dimensions (e, x, z).
        lifetime_model = self.cfg.customization.lifetime_model(dims=self.dims.get_subset(("t", "r", "s", "p")), time_letter="t")
        lifetime_model.set_prms(mean=self.parameters["Lifetime"])
        assert stock.dims.letters == ("t", "r", "s", "p", "e", "x", "z"), stock.dims.letters
        self._sf = lifetime_model.sf[..., np.newaxis, np.newaxis, np.newaxis]
        # Length of each time step (e.g. 0.25 for quarterly steps): flows are annual rates, stocks are masses.
        self._interval_lengths = lifetime_model._t.interval_lengths
        # Deprived rate cast to the stock dimensions
        self._deprived_rate = self.parameters["DeprivedRate"].cast_to(stock.dims).values

        stock._stock_by_cohort[...] = 0.0
        stock._outflow_by_cohort[...] = 0.0
        stock.stock.values[...] = 0.0
        stock.outflow.values[...] = 0.0

    def _compute_stock_step(self, i_t: int):
        """
        Compute the End use stock and its outflow for time step i_t, cohort by cohort.

        Each cohort c (the time step in which it entered the stock) leaves the stock according to the lifetime
        distribution: the share of the cohort still in stock at the end of the previous time step that leaves in
        this time step is the conditional probability (sf[t-1,c] - sf[t,c]) / sf[t-1,c]. If sf[t-1,c] = 0, i.e.
        the cohort has outlived its lifetime, everything left of it leaves.
        The share DeprivedRate of the outflow is not reachable for waste collection: it stays in the stock, in its
        own cohort, and is subject to the lifetime distribution again in the next time steps.
        Without deprived volumes, this gives the same results as flodym's InflowDrivenDSM.
        """
        stock = self.stocks["End use stock"]
        sf = self._sf
        dt = self._interval_lengths[i_t]
        deprived_rate = self._deprived_rate[i_t]

        # Mass leaving each cohort in this time step (before deprivation)
        outflow = np.zeros(stock._stock_by_cohort.shape[1:]) # c, r, s, p, e, x, z
        stock_prev = stock._stock_by_cohort[i_t - 1, :i_t] if i_t > 0 else None
        if i_t > 0:
            sf_prev = sf[i_t - 1, :i_t]
            sf_now = sf[i_t, :i_t]
            leaving_share = np.divide(sf_prev - sf_now, sf_prev, out=np.ones(np.broadcast(sf_prev, sf_now).shape), where=(sf_prev > 0))
            outflow[:i_t] = stock_prev * leaving_share
        new_cohort = stock.inflow.values[i_t] * dt
        outflow[i_t] = new_cohort * (1.0 - sf[i_t, i_t])

        # Deprived volumes stay in their cohort
        outflow_net = outflow * (1.0 - deprived_rate)

        if i_t > 0:
            stock._stock_by_cohort[i_t, :i_t] = stock_prev - outflow_net[:i_t]
        stock._stock_by_cohort[i_t, i_t] = new_cohort - outflow_net[i_t]
        stock._outflow_by_cohort[i_t] = outflow_net / dt
        stock.stock.values[i_t] = stock._stock_by_cohort[i_t].sum(axis=0)
        stock.outflow.values[i_t] = outflow_net.sum(axis=0) / dt
        return (outflow - outflow_net).sum(axis=0) / dt # deprived volumes (annual rate)

    def compute_circular_mfa(self, with_start_value_and_growth_rate: bool = False, production_driven: bool = False):
        """
        Compute the circular MFA of plastics, i.e. explicitely accounting for recycling loops and reuse cycles.

        If production_driven, the exogenous driver is the domestic demand for polymers (DomesticDemand), and
        reused plastics come on top of the new plastics entering the stock. Otherwise, the exogenous driver is
        the final demand (FinalDemand, or its start value and growth rate), which is met by new and reused plastics.
        """

        logging.info("mfa_system - compute_circular_mfa")

        # Abbreviation for better readability
        prm = self.parameters
        flw = self.flows
        stk = self.stocks

        # Define auxiliary flows for the MFA system in addition to the main flows defined in plastics_definition.py
        aux = {
            # Reuse
            "ReuseRate": self.get_new_array(dim_letters=("r", "t", "s", "p", "z")),
            # from final demand back to production
            "DomesticInputManufacturing": self.get_new_array(dim_letters=("r", "t", "s", "p", "e", "x")),
            "ImportNew": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
            "ExportNew": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
            "NetImport": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
            # Stock
            "StockInflow": self.get_new_array(dim_letters=("r", "t", "s", "p", "e", "x", "z")),
            # EOL plastics
            "DeprivedEOL": self.get_new_array(dim_letters=("t", "r", "s", "p", "e", "x", "z")),
            "CollectedWaste": self.get_new_array(dim_letters=("r", "t", "s", "p", "e", "x", "z")),
            "UtilisedWaste": self.get_new_array(dim_letters=("r", "t", "s", "p", "e", "x", "z")),
            "SortedWaste": self.get_new_array(dim_letters=("r", "t", "s", "p", "w", "e", "x", "z")),
            "SortedEOL_agg": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
            "SortedEOL_inclImports": self.get_new_array(dim_letters=("r", "t", "s", "p", "w", "e", "x")),
            # Reuse
            "ReusedPlastics": self.get_new_array(dim_letters=("r", "t", "s", "p", "e", "x", "z")),
            # Recycling
            "RecyclingConversionRate": self.get_new_array(dim_letters=("r", "t", "s", "p", "w", "m", "x")),
            "PrimaryContent": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
            "RecycledContent": self.get_new_array(dim_letters=("r", "t", "s", "p", "e")),
    }

        # Time steps are taken from the time dimension (e.g. yearly or sub-annual items such as 2018, 2018.25, ...).
        # Flows looping back through reuse and recycling re-enter the system one time step later,
        # i.e. at the next item of the time dimension.
        time_items = sorted(self.dims["t"].items)

        Nr = len(self.dims["r"].items)
        Nt = len(self.dims["t"].items)
        Ns = len(self.dims["s"].items)
        Np = len(self.dims["p"].items)
        Ne = len(self.dims["e"].items)
        Nw = len(self.dims["w"].items)
        Nm = len(self.dims["m"].items)
        Nx = len(self.dims["x"].items)
        Nz = len(self.dims["z"].items)

        logging.info('Building ReuseRate parameter with MaxReuseCycles')
        for r in np.arange(0,Nr):
            for t in np.arange(0,Nt):
                for s in np.arange(0,Ns):
                    for p in np.arange(0,Np):

                        max_reuse_cycles = int(prm["MaxReuseCycles"].values[r,t,s,p])
                        for z in np.arange(0,Nz):
                            if z < max_reuse_cycles:
                                aux["ReuseRate"].values[r,t,s,p,z] = prm["ReuseRate"].values[r,t,s,p]
                            else:
                                aux["ReuseRate"].values[r,t,s,p,z] = 0.0

        logging.info('Building RecyclingConversionRate parameter with MaxMechanicalRecyclingCycles')
        for r in np.arange(0,Nr):
            for t in np.arange(0,Nt):
                for s in np.arange(0,Ns):
                    for p in np.arange(0,Np):

                        max_mechanical_recycling_cycles = int(prm["MaxMechanicalRecyclingCycles"].values[r,t,s,p])

                        for w in np.arange(0,Nw):
                            for m in np.arange(0,Nm):

                                for x in np.arange(0,Nx):
                                    if x < max_mechanical_recycling_cycles:
                                        aux["RecyclingConversionRate"].values[r,t,s,p,w,m,x] = prm["RecyclingConversionRate"].values[r,t,s,p,w,m]
                                    else:
                                        aux["RecyclingConversionRate"].values[r,t,s,p,w,m,x] = 0.0

###############################################################################################

        ### REUSE & RECYCLING CYCLES
        logging.info("mfa_system - REUSE & RECYCLING CYCLES")

        self._init_stock_by_cohort()

        for i_t, t in enumerate(time_items):
            logging.info(f"Computing CE for year {t}.")
            t_prev = time_items[i_t - 1] if i_t > 0 else None # previous time step

            # Reused and mechanically recycled plastics from the previous time step re-enter the system
            if t_prev is not None:
                self._shift_cycles(t, t_prev)

            if production_driven:
                self._compute_demand_side_production_driven(t, aux)
            else:
                self._compute_demand_side_final_demand_driven(t, t_prev, aux, with_start_value_and_growth_rate)

###############################################################################################

            ### END USE STOCK
            #logging.info("mfa_system - END USE STOCK")

            aux["StockInflow"][{'t': t}] = flw["Plastics market => End use stock"][{'t': t}] + flw["Reuse => End use stock"][{'t': t}]
            stk["End use stock"].inflow[{'t': t}] = aux["StockInflow"][{'t': t}]

            # Stock and outflow for this time step, incl. deprived volumes staying in the stock (see _compute_stock_step)
            aux["DeprivedEOL"].values[i_t] = self._compute_stock_step(i_t)

###############################################################################################

            ### EOL PLASTICS
            #logging.info("mfa_system - EOL PLASTICS")

            # Stock outflow net of deprived volumes.
            # DeprivedRate = Share of total generated waste (according to stock dynamics modelling) that is not actually reachable in reality.
            flw["End use stock => Waste collection"][{'t': t}] = stk["End use stock"].outflow[{'t': t}]
            
            ### WASTE COLLECTION & UTILISATION
            #logging.info("mfa_system - WASTE COLLECTION & UTILISATION")

            aux["CollectedWaste"][...] = flw["End use stock => Waste collection"] * prm["EoLCollectionRate"]
            aux["UtilisedWaste"][...] = aux["CollectedWaste"] * prm["EoLUtilisationRate"]

            flw["Waste collection => LITTERING sysenv"][...] = (flw["End use stock => Waste collection"] - aux["CollectedWaste"]) # F_5_0_Littering
            flw["Waste collection => DEFAULT TREATMENT sysenv"][...] = (aux["CollectedWaste"] - aux["UtilisedWaste"]) # F_5_0_DefaultTreatment

            flw["Waste collection => Reuse"][{'t': t}] = aux["UtilisedWaste"][{'t': t}] * aux["ReuseRate"][{'t': t}]
            aux["ReusedPlastics"][{'t': t}] = aux["UtilisedWaste"][{'t': t}] * aux["ReuseRate"][{'t': t}] # incl. "c" dimension for subtracting from collected waste
            flw["Waste collection => Waste sorting"][{'t': t}] = aux["UtilisedWaste"][{'t': t}] - aux["ReusedPlastics"][{'t': t}]

            ### WASTE SORTING
            #logging.info("mfa_system - WASTE SORTING")

            aux["SortedWaste"][...] = flw["Waste collection => Waste sorting"] * prm["SortingRate"]

            flw["Waste sorting => Sorted waste market"].set_values(aux["SortedWaste"].values.copy())
            flw["Waste sorting => sysenv"].set_values(aux["SortedWaste"].values.copy())

            #waste_categories = self.dims.get_subset("w").dim_list[0].items
            waste_categories = self.dims["w"].items
            if self.cfg.customization.waste_not_for_recycling:
                try:
                    waste_not_for_recycling_ix = [waste_categories.index(k) for k in self.cfg.customization.waste_not_for_recycling]
                    waste_for_recycling = set(waste_categories) - set(self.cfg.customization.waste_not_for_recycling)
                except ValueError:
                    print('\nERROR: config Waste_Types_Not_For_Recycling does not match defined Classification Plastic_waste\n')
                    raise
            else:
                waste_not_for_recycling_ix = []
                #logging.warning('config: waste_not_for_recycling is empty! We assume all waste types are for recycling.')
            
            for w in np.arange(0, len(waste_categories)):
                if w in waste_not_for_recycling_ix:
                    flw["Waste sorting => Sorted waste market"].values[:,:,:,:,:,w,:,:] = 0
                else:
                    flw["Waste sorting => sysenv"].values[:,:,:,:,:,w,:,:] = 0


            ### SORTED WASTE MARKET
            #logging.info("mfa_system - SORTED WASTE MARKET")

            dim_letters_wo_waste = ("r","t","s","p","e","x")
            dim_letters_waste = ("r","t","s","p","w","e","x")

            # Domestic sorted waste by cycle, aggregated over reuse cycles
            domestic_sorted = flw["Waste sorting => Sorted waste market"].sum_to(dim_letters_waste)

            # Import of sorted waste as import RATE
            # ImportRateSortedWaste gives which waste categories are imported (as a % of total domestic sorted waste,
            # summed over all waste categories and cycles)
            aux["SortedEOL_agg"][...] = flw["Waste sorting => Sorted waste market"] # sum over w, x, z
            flw["sysenv => Sorted waste market"][...] = aux["SortedEOL_agg"] * prm["ImportRateSortedWaste"] # F_0_7_ImportSorted
            # Assumption: imported sorted waste has the same mechanical recycling cycle distribution (x) as domestic sorted waste.
            share_cycle = self._safe_share(domestic_sorted.sum_to(dim_letters_wo_waste), aux["SortedEOL_agg"])
            imported_sorted = flw["sysenv => Sorted waste market"].sum_to(("r","t","s","p","w","e")) * share_cycle
            aux["SortedEOL_inclImports"][...] = domestic_sorted + imported_sorted.sum_to(dim_letters_waste)

            # Export of sorted waste as export RATE
            # ExportRateSortedWaste gives which waste categories are exported (as a % of total SortedEOL_inclImports)
            flw["Sorted waste market => sysenv"][...] = aux["SortedEOL_inclImports"] * prm["ExportRateSortedWaste"] # F_7_0_ExportSorted (sum over x)
            export_rate_total = prm["ExportRateSortedWaste"].sum_to(("r","t","s","p","w")) # sum over destination regions

            # Net domestic input of sorted waste into recycling
            flw["Sorted waste market => Recycling"][...] = aux["SortedEOL_inclImports"] - aux["SortedEOL_inclImports"] * export_rate_total # F_7_8_SortedEOL

###############################################################################################

            ### RECYCLING
            #logging.info("mfa_system - RECYCLING")

            # Recycled plastics
            flw["Recycling => NON-MECH sysenv"][...] = flw["Sorted waste market => Recycling"] * aux["RecyclingConversionRate"]
            # Losses
            flw["Recycling => LOSSES sysenv"][...] = (flw["Sorted waste market => Recycling"].sum_to(dim_letters_wo_waste) 
                                                        - flw["Recycling => NON-MECH sysenv"].sum_to(dim_letters_wo_waste))
            # Mechanical recycling
            w_type = "Mechanical recycling"
            m_type = "Granulate"
            flw["Recycling => Recyclate market"][...] = flw["Recycling => NON-MECH sysenv"][{'m': m_type}]
            flw["Recycling => NON-MECH sysenv"][{'m': m_type}] = 0 # To respect mass balance, as mech. recycled polymers are sent back to "Polymer market"


###############################################################################################
###############################################################################################

    def get_flows_as_dataframes(self, flow_names=[]):
        """Retrieve flows as pandas DataFrames from the MFA system."""
        if not flow_names:
            flow_names = list(self.flows.keys())
        dfs = {flow_name: self.flows[flow_name].to_df(sparse=True) for flow_name in flow_names}
        dfs_index_reset = {flow_name: df.reset_index() for flow_name, df in dfs.items()}
        return dfs_index_reset

    def aggregate_flows_by_age_cohort(self, flows_dfs, flow_names=[]):
        """Aggregate flow DataFrames by age-cohort."""
        if flow_names:
            flows_dfs = {flow_name: df for flow_name, df in flows_dfs.items() if flow_name in flow_names}
        for flow_name, df in flows_dfs.items():
            if 'age-cohort' in df.columns:
                logging.debug(f"Aggregating {flow_name}.")
                group_cols = [c for c in df.columns if (c != 'age-cohort' and c != 'value')]
                grouped = df.groupby(group_cols, as_index=False, sort=False).sum()
                df_agg = grouped.get(group_cols + ['value'])
                flows_dfs[flow_name] = df_agg
                logging.debug(df_agg.columns)
        return flows_dfs