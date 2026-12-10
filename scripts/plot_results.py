#!/usr/bin/env python3
"""Generate two scientific figures from verified local evidence; outputs must be new."""
import argparse
from io import StringIO
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
from clustering_study.experiment import verify_run

BG, INK, MUTED = '#f8f1e3', '#292621', '#5a5046'
COLORS = {'random':'#9a392d', 'plus':'#006b62', 'bisect':'#685280'}
NAMES = {'random':'Random start', 'plus':'k-means++', 'bisect':'Bisecting'}
TITLES = {'separated':'Separated', 'overlap':'Overlapping', 'anisotropic':'Stretched'}


def decorate(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=10, length=3)
    for side in ('right', 'top'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color('#a69684')


def save(fig, output, name):
    fig.savefig(output/f'{name}.png',dpi=180,facecolor=BG)
    svg=StringIO()
    fig.savefig(svg,format='svg',facecolor=BG,metadata={'Date':None})
    with (output/f'{name}.svg').open('x',encoding='utf-8') as file:
        file.write('\n'.join(line.rstrip() for line in svg.getvalue().splitlines())+'\n')
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    record=verify_run(args.run)
    config=record['config']
    if config['cases']!=['separated','overlap','anisotropic'] or config['methods']!=['random','plus','bisect']:
        raise ValueError('Figure layout requires the three documented cases and methods')
    args.output.mkdir(parents=True,exist_ok=False)
    plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'clustering-study-v3'})
    fig,axes=plt.subplots(2,3,figsize=(12,7.4),facecolor=BG,sharex='col',sharey='row')
    fig.subplots_adjust(left=.098,right=.97,top=.76,bottom=.215,hspace=.24,wspace=.16)
    fig.text(.063,.928,'Clustering quality across geometries',color=INK,fontfamily='DejaVu Serif',fontsize=26)
    fig.text(.063,.862,f'{len(record["runs"])} recorded fits · all planned dataset and initialization seeds',
             color=MUTED,fontsize=13)
    lower_bounds={metric:min(-.08,min(r[metric] for r in record['runs'])-.05)
                  for metric in ('ari','silhouette')}
    for col,case in enumerate(config['cases']):
        for row,metric in enumerate(['ari','silhouette']):
            ax=axes[row,col];decorate(ax)
            ax.set_axisbelow(True)
            ax.grid(axis='y',color='#d9cdbb',linewidth=.8)
            for j,method in enumerate(config['methods']):
                runs=sorted((r for r in record['runs'] if r['case']==case and r['method']==method),key=lambda r:(r['dataset_seed'],r['init_seed']))
                values=np.array([r[metric] for r in runs],dtype=float)
                if not np.isfinite(values).all():raise ValueError('Undefined metric cannot be plotted as a number')
                xs=j+np.linspace(-.14,.14,len(values))
                color=COLORS[method]
                ax.scatter(xs,values,s=17,color=color,alpha=.4,zorder=2)
                q1,med,q3=np.quantile(values,[.25,.5,.75])
                ax.vlines(j,values.min(),values.max(),color=color,alpha=.45,lw=1,zorder=3)
                ax.vlines(j,q1,q3,color=color,lw=6,zorder=4)
                ax.scatter([j],[med],color=INK,s=35,marker='_',zorder=5)
            ax.set_xticks(range(3),[NAMES[m] for m in config['methods']], fontsize=10)
            ax.set_xlim(-.4,2.4)
            ax.set_ylim(lower_bounds[metric],1.08)
            if row==0:ax.set_title(TITLES[case],color=INK,fontfamily='DejaVu Serif',fontsize=16,pad=12)
            if col==0:ax.set_ylabel('Adjusted Rand index' if metric=='ari' else 'Silhouette score',color=INK,fontsize=12)
    count=len(config['dataset_seeds'])*len(config['init_seeds'])
    fig.text(.063,.132,'Dots: every fit   /   Thick bar: middle 50%   /   Dark mark: median   /   Thin line: min–max',
             color=INK,fontsize=11)
    fig.text(.063,.090,f'{count} fits per method and geometry. ARI compares with generating labels. Silhouette measures separation.',
             color=MUTED,fontsize=10)
    fig.text(.063,.050,f'CPU fits on synthetic data · {config["n"]} points, k = {config["k"]} · source {record["commit"][:7]}',
             color=MUTED,fontsize=10)
    save(fig,args.output,'quality-overview')

    fig,axes=plt.subplots(2,3,figsize=(12,7.65),facecolor=BG,sharex='col',sharey='col')
    fig.subplots_adjust(left=.158,right=.977,top=.77,bottom=.245,hspace=.15,wspace=.27)
    ds=config['dataset_seeds'][0];seed=config['init_seeds'][0]
    fig.text(.043,.931,'How k-means++ partitions three geometries',color=INK,fontfamily='DejaVu Serif',fontsize=25)
    fig.text(.043,.867,f'Fixed dataset seed {ds} and initialization seed {seed} · {config["n"]} generated points per geometry',
             color=MUTED,fontsize=12)
    fig.text(.043,.647,'Generating\ngroups',color=INK,fontfamily='DejaVu Serif',fontsize=12,va='center')
    fig.text(.043,.365,'k-means++\nassignments',color=INK,fontfamily='DejaVu Serif',fontsize=12,va='center')
    palette=ListedColormap([COLORS['plus'],COLORS['random'],COLORS['bisect']])
    for col,case in enumerate(config['cases']):
        run=next(r for r in record['runs'] if r['case']==case and r['dataset_seed']==ds and r['init_seed']==seed and r['method']=='plus')
        with np.load(args.run/f'{case}-{ds}.npz',allow_pickle=False) as data:x,y=data['x'],data['y']
        labels=np.asarray(run['labels']);centers=np.asarray(run['centers'])
        # Colors identify clusters within each panel, not a claimed cross-panel label mapping.
        for row,values in enumerate([y,labels]):
            ax=axes[row,col];decorate(ax)
            ax.scatter(x[:,0],x[:,1],c=values,cmap=palette,vmin=0,vmax=2,s=13,alpha=.67,linewidths=0)
            ax.set_aspect('equal',adjustable='box')
            if row==0:ax.set_title(TITLES[case],color=INK,fontfamily='DejaVu Serif',fontsize=15,pad=10)
            if row==1:
                ax.scatter(centers[:,0],centers[:,1],marker='X',s=75,c=INK,edgecolors=BG,linewidths=1,zorder=4)
                box=ax.get_position(original=True)
                fig.text((box.x0+box.x1)/2,.174,f'ARI {run["ari"]:.3f}   /   silhouette {run["silhouette"]:.3f}',
                         color=INK,fontsize=11,ha='center')
    fig.text(.043,.107,'Dark × marks learned centroids. Colors distinguish groups within each panel.',color=INK,fontsize=11)
    fig.text(.043,.067,'Horizontal x₁ and vertical x₂ share limits within each column. Colors can change between rows.',color=MUTED,fontsize=10)
    fig.text(.043,.031,f'Recorded CPU fit on synthetic data · source {record["commit"][:7]}',color=MUTED,fontsize=10)
    save(fig,args.output,'geometry-gallery')
    print(args.output)


if __name__=='__main__':main()
