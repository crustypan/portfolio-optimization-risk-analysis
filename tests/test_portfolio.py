import os
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.data import ASSETS, CFG, load
from src.portfolio import STRATEGIES, execute, signals, simulate


class Accounting(unittest.TestCase):
    def test_two_assets_and_deployment(self):
        capital=100000.
        new,buy,sell,fee=execute(np.zeros(2),capital,np.array([.5,.5]),.001)
        np.testing.assert_allclose(new,np.repeat(capital/1.001/2,2))
        self.assertAlmostEqual(buy+fee,capital)
        self.assertEqual(sell,0.)
        # One asset earns 20%. Prior holdings of 50 and 50 have become 60 and 50.
        # To restore 50/50, sell 5.005, buy 4.995, and pay 0.010.
        updated,buy,sell,fee=execute(np.array([60.,50.]),0.,np.array([.5,.5]),.001)
        np.testing.assert_allclose(updated,[54.995,54.995])
        np.testing.assert_allclose([buy,sell,fee],[4.995,5.005,.01])


class HistoricalDesign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ["PORTFOLIO_RAW"])
        _,cls.r,rf,*_=load(cls.raw)
        cls.rf=rf.rf
        cls.orders=signals(cls.r,cls.rf,3)

    def test_calendar_constraints_and_cutoff(self):
        w=self.orders[ASSETS]
        self.assertTrue((w>=0).all().all())
        np.testing.assert_allclose(w.sum(axis=1),1)
        self.assertEqual(len(self.orders),32*4)
        self.assertTrue((self.orders.cutoff<self.orders.date).all())
        self.assertTrue((self.orders.date<self.orders.first_new_return).all())

    def test_future_perturbation_cannot_change_past(self):
        cutoff=pd.Timestamp("2021-04-01")
        changed=self.r.copy()
        changed.loc[changed.index>cutoff,"SPY"]+=.001
        cash=self.rf.copy()
        cash.loc[cash.index>cutoff]+=.00003
        alternative=signals(changed,cash,3)
        pd.testing.assert_frame_equal(self.orders.query("date<=@cutoff"),alternative.query("date<=@cutoff"))
        for name in STRATEGIES:
            actual,trades=simulate(self.r,self.orders,5,name)
            test,test_trades=simulate(changed,alternative,5,name)
            pd.testing.assert_frame_equal(actual.loc[:cutoff],test.loc[:cutoff])
            pd.testing.assert_frame_equal(trades.query("date<=@cutoff"),test_trades.query("date<=@cutoff"))

    def test_zero_cost_and_trade_replay(self):
        for name in STRATEGIES:
            gross, trades=simulate(self.r,self.orders,0,name)
            self.assertEqual(gross.fee.sum(),0)
            # Independent return path, using drifted weights and daily asset returns.
            nav=CFG["initial_usd"]
            weights=np.zeros(len(ASSETS))
            s=trades.set_index("date")
            for day, row in self.r.loc[gross.index].iterrows():
                asset=weights*(1+row.to_numpy())
                factor=1+weights@row.to_numpy()
                nav*=factor
                weights=asset/factor
                if day in s.index:
                    weights=s.loc[day,ASSETS].to_numpy(dtype=float)
                self.assertAlmostEqual(nav,gross.at[day,"nav"],places=6)
            net, nt=simulate(self.r,self.orders,5,name)
            self.assertLess(net.nav.iloc[-1],nav)
            for row in nt.itertuples():
                d=row.date
                nxt=self.r.index[self.r.index.get_loc(d)+1]
                w=self.orders.query("date==@d and strategy==@name")[ASSETS].iloc[0]
                self.assertAlmostEqual(row.before_nav-row.fee_usd,row.after_nav,places=7)
                self.assertAlmostEqual(row.after_nav*(1+w@self.r.loc[nxt]),net.at[nxt,"nav"],places=7)

