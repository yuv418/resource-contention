# Given relevant dataframes, helper functions to visualize them and plot.
#

import pandas as pd
import hvplot.pandas

# https://stackoverflow.com/questions/52484129/merge-two-pandas-dataframes-based-on-approximate-or-exact-matches
def merge_by_approx(left, right, left_key, right_key=None):
    if right_key == None:
        right_key = left_key
        left = left.rename(columns={left_key: f'left_{left_key}'})
    return pd.merge_asof(left,right,left_on=f'left_{left_key}',right_on=right_key,direction='forward')

#def plot_1d(data):
#    data.hvplot.scatter()
