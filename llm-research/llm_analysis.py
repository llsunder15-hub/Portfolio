"""Run: python llm_analysis.py path/to/open_weight_llms.csv [output_dir].
Python dependencies: pandas, numpy, matplotlib, scikit-learn.
MCA computed as CA of the full indicator matrix.
All visual encodings have legends; CSV exports identify every repository and category.
"""
import sys, pathlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics import adjusted_rand_score

inp=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'figures'); out.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(inp,low_memory=False)
assert not d.Model_ID.duplicated().any()
d['Year']=pd.to_datetime(d.Date_of_release).dt.year
def arch(x):
 if pd.isna(x): return np.nan
 if x.startswith('Hybrid'): return 'Hybrid'
 if x.startswith('Decoder-only Transformer'): return 'Decoder-only'
 if x.startswith('Encoder-decoder'): return 'Encoder-decoder'
 return 'Other architecture'
d['Architecture']=d.Algorithm.map(arch)
d['Experts']=d.Type_of_model.map(lambda x: np.nan if pd.isna(x) else 'MoE' if x.startswith('MoE') else 'Dense' if x=='Dense' else np.nan)
d['Task']=d.Pipeline_tag.map({'text-generation':'Text generation','image-text-to-text':'Multimodal','any-to-any':'Multimodal'})
d['License group']=d.License.map(lambda x: np.nan if pd.isna(x) else 'Apache-2.0' if x=='apache-2.0' else 'MIT' if x=='mit' else 'Llama-specific' if x.startswith('llama') else 'Other license')
d['Size']=pd.cut(d.Number_of_Parameters/1e9,[0,4,10,30,np.inf],labels=['≤4B','4–10B','10–30B','>30B'])
cols=['Architecture','Experts','Task','License group','Size']
a=d.dropna(subset=cols).copy()
Z=pd.get_dummies(a[cols].astype(str),prefix_sep=': ',dtype=float)
P=Z.to_numpy()/Z.to_numpy().sum(); r=P.sum(axis=1); c=P.sum(axis=0)
S=(P-r[:,None]*c[None,:])/np.sqrt(r[:,None]*c[None,:])
u,s,vt=np.linalg.svd(S,full_matrices=False)
eig=s*s; q=len(cols); n_dim=max(2,int((eig>1/q).sum()))
F=u*s/np.sqrt(r[:,None]); G=vt.T*s/np.sqrt(c[:,None])
print('MCA n',len(a),'dimensions',n_dim,'inertia',eig[:10], 'pct',eig[:10]/eig.sum()*100)
print('categories',pd.DataFrame({'category':Z.columns,'axis1':G[:,0],'axis2':G[:,1],'contrib1':c*G[:,0]**2/eig[0],'contrib2':c*G[:,1]**2/eig[1]}).to_string(index=False))
pd.DataFrame({'dimension':np.arange(1,len(eig)+1),'inertia':eig,'percent':100*eig/eig.sum()}).to_csv(out/'mca_inertia.csv',index=False)
X=F[:,:n_dim]
scores=[]
for k in range(2,9):
 km=KMeans(k,n_init=20,random_state=42).fit(X)
 score=silhouette_score(X,km.labels_,sample_size=min(2500,len(X)),random_state=42)
 scores.append((k,score,km.inertia_))
print('scores',scores)
k=max(scores,key=lambda x:x[1])[0]
km=KMeans(k,n_init=30,random_state=42).fit(X)
a['Cluster']=km.labels_+1
print('stability ARI',adjusted_rand_score(km.labels_,KMeans(k,n_init=30,random_state=123).fit(X).labels_))
print('cluster profile')
for cl,g in a.groupby('Cluster'):
 print(cl,len(g),'year',g.Year.median(),'downloads',g.Number_of_downloads_30d.median(),'likes',g.Number_of_likes.median())
 for col in cols:print(col,g[col].value_counts(normalize=True).head(3).round(3).to_dict())
print('YEAR STATS')
for year,g in d.groupby('Year'):
 print(year,len(g),'MCA included',sum(a.Year==year),'MoE',g.Experts.eq('MoE').sum(),g.Experts.notna().sum(),'hybrid',g.Architecture.eq('Hybrid').sum(),'arch known',g.Architecture.notna().sum(),'context median',g.Context_length.median(),'context N',g.Context_length.notna().sum(),'param median',g.Number_of_Parameters.median()/1e9,'param p90',g.Number_of_Parameters.quantile(.9)/1e9,'<=4B share',g.Number_of_Parameters.le(4e9).sum()/g.Number_of_Parameters.notna().sum())
# Plot settings and consistent encodings.
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160})
def base(figsize=(8.5,4.8)):
 fig,ax=plt.subplots(figsize=figsize,layout='constrained')
 ax.axhline(0,color='#b0b7bf',lw=.7);ax.axvline(0,color='#b0b7bf',lw=.7)
 ax.set_xlabel(f'Dimension 1 ({eig[0]/eig.sum():.1%} raw inertia)');ax.set_ylabel(f'Dimension 2 ({eig[1]/eig.sum():.1%} raw inertia)')
 return fig,ax
def save(fig,name):
 fig.savefig(out/name,dpi=260)
 plt.close(fig)

# Global map: plot ALL 16 categories; numbers match the complete legend.
# Label offsets are in points, not data units. Lines point to the exact location.
group_style={'Architecture':('#0072B2','D'), 'Experts':('#D55E00','s'),
             'Task':('#009E73','^'), 'License group':('#8E5EA2','P'),
             'Size':('#B07800','v')}
offsets=[(26,24),(8,8),(-10,-13),(10,-9),(32,-13),(-6,12),
         (-12,-17),(-31,15),(-18,-23),(7,10),(15,-15),(-32,-5),
         (-18,25),(14,10),(-9,14),(10,-14)]
fig,ax=base((9.6,5.3))
ax.scatter(F[:,0],F[:,1],s=8,c='#9aa6b2',alpha=.16,zorder=1)
handles=[Line2D([],[],marker='o',ls='',color='#77838f',markersize=5,label='Repository (n=%s)'%format(len(a),','))]
category_rows=[]
for i,col in enumerate(Z.columns):
 group,category=col.split(': ',1); color,marker=group_style[group]; code=f'{i+1:02d}'
 ax.scatter(G[i,0],G[i,1],s=40,c=color,marker=marker,zorder=4,edgecolor='white',linewidth=.6)
 ax.annotate(code,G[i,:2],xytext=offsets[i],textcoords='offset points',
             fontsize=9,fontweight='bold',color=color,zorder=6,ha='center',va='center',
             bbox=dict(boxstyle='round,pad=.14',fc='white',ec='none',alpha=.94),
             arrowprops=dict(arrowstyle='-',color=color,lw=.65,shrinkA=2,shrinkB=3))
 handles.append(Line2D([],[],marker=marker,ls='',color=color,markersize=6,label=f'{code}  {group}: {category}'))
 category_rows.append({'Category_ID':code,'Variable':group,'Category':category,'MCA1':G[i,0],'MCA2':G[i,1],
                       'Contribution_dim1':c[i]*G[i,0]**2/eig[0],'Contribution_dim2':c[i]*G[i,1]**2/eig[1]})
ax.margins(x=.15,y=.10)
ax.legend(handles=handles,title='Complete point legend',bbox_to_anchor=(1.02,1),loc='upper left',
          fontsize=9.4,title_fontsize=11,frameon=False,labelspacing=.55)
ax.set_title('Global MCA: repositories and all active categories')
save(fig,'global.png')
pd.DataFrame(category_rows).to_csv(out/'category_coordinates.csv',index=False)

# Temporal plot: symbols AND colors identify years; outlined symbols are group means.
fig,ax=base()
colors=['#777777','#0072B2','#009E73','#E69F00','#CC79A7'];markers=['o','s','^','D','P']
year_handles=[]
for year,col,m in zip(sorted(a.Year.unique()),colors,markers):
 mask=a.Year.to_numpy()==year
 ax.scatter(F[mask,0],F[mask,1],s=22,alpha=.30,color=col,marker=m)
 ax.scatter(*F[mask,:2].mean(axis=0),s=100,marker=m,color=col,edgecolor='black',linewidth=1.1,zorder=5)
 year_handles.append(Line2D([],[],marker=m,ls='',color=col,markersize=7,label=f'{year} (n={mask.sum():,})'))
year_handles.append(Line2D([],[],marker='o',ls='',markerfacecolor='white',markeredgecolor='black',markersize=9,label='Large outlined symbol: annual mean'))
ax.legend(handles=year_handles,title='Repository creation year',bbox_to_anchor=(1.02,1),loc='upper left',fontsize=9,frameon=False)
ax.set_title('MCA by repository creation year')
save(fig,'years.png')

# Popularity: gray layer makes tiny/zero-size repositories visible;
# blue circle AREA is directly proportional to each untransformed count.
for col,fn,title in [('Number_of_downloads_30d','downloads.png','30-day downloads'),('Number_of_likes','likes.png','Likes')]:
 fig,ax=base()
 v=a[col].to_numpy(); idx=np.argsort(-v); scale=900/max(v.max(),1)
 ax.scatter(F[:,0],F[:,1],s=6,color='#9ca3af',alpha=.23,zorder=1)
 ax.scatter(F[idx,0],F[idx,1],s=v[idx]*scale,c='#0072B2',alpha=.38,edgecolors='none',zorder=2)
 vals=[float(v.max()),float(v.max()/10),float(v.max()/100)]
 handles=[ax.scatter([],[],s=x*scale,c='#0072B2',alpha=.38,label=f'{x:,.0f}') for x in vals]
 handles.append(Line2D([],[],marker='o',ls='',color='#9ca3af',markersize=4,label='Repository location\n(includes zero/tiny values)'))
 ax.legend(handles=handles,title=f'{title}\nBubble area ∝ count',bbox_to_anchor=(1.02,1),loc='upper left',
           fontsize=10,frameon=False,labelspacing=1.5,borderpad=.5)
 ax.set_title(f'Popularity on MCA map: {title.lower()}')
 save(fig,fn)

# Cluster legend: colors, marker shapes and sample sizes identify every group.
fig,ax=base((9.2,4.8))
cluster_names={1:'Other architecture',2:'Decoder, other license',3:'MIT decoder',
               4:'Mostly multimodal',5:'Apache text decoder',6:'Large MoE',
               7:'Small encoder-decoder',8:'Llama-license decoder'}
cluster_colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#7654A6','#56B4E9','#555555']
cluster_markers=['o','s','^','D','P','v','X','h']
cluster_handles=[]
for cl,color,m in zip(sorted(a.Cluster.unique()),cluster_colors,cluster_markers):
 mask=a.Cluster.to_numpy()==cl
 ax.scatter(F[mask,0],F[mask,1],s=23,alpha=.38,color=color,marker=m)
 # Names refer to the specific seeded fit documented in the report.
 cluster_handles.append(Line2D([],[],marker=m,ls='',color=color,markersize=7,
                        label=f'{cl}: {cluster_names.get(cl,"Cluster")} (n={mask.sum():,})'))
ax.legend(handles=cluster_handles,title='Cluster ID and profile',bbox_to_anchor=(1.02,1),loc='upper left',fontsize=9.5,frameon=False)
ax.set_title('K-means clusters on MCA dimensions 1 and 2')
save(fig,'clusters.png')
profile=[]
for cl,g in a.groupby('Cluster'):
 row={'cluster':cl,'n':len(g),'median_year':g.Year.median(),'median_downloads_30d':g.Number_of_downloads_30d.median(),'median_likes':g.Number_of_likes.median()}
 for col in cols:
  for cat,val in g[col].value_counts(normalize=True).items():row[f'{col}: {cat}']=val
 profile.append(row)
pd.DataFrame(profile).fillna(0).to_csv(out/'cluster_profiles.csv',index=False)
pd.DataFrame(scores,columns=['k','silhouette','inertia']).to_csv(out/'cluster_validation.csv',index=False)
a[['Model_ID','Year','Cluster','Number_of_downloads_30d','Number_of_likes']+cols].assign(MCA1=F[:,0],MCA2=F[:,1]).to_csv(out/'model_coordinates.csv',index=False)
fig,ax=plt.subplots(figsize=(7.2,3.4),layout='constrained')
g=d.groupby('Year');xx=np.array(sorted(d.Year.unique()));moe=g.Experts.apply(lambda v:v.eq('MoE').sum()/v.notna().sum());hyb=g.Architecture.apply(lambda v:v.eq('Hybrid').sum()/v.notna().sum())
ax.plot(xx,moe*100,'o-',label='MoE among known model types',color='#0072B2');ax.plot(xx,hyb*100,'s-',label='Hybrid among known architectures',color='#D55E00');ax.set_xticks(xx);ax.set_ylabel('Share of known records (%)');ax.legend();ax.set_title('Architectural changes by repository creation year');save(fig,'trend.png')

# Extended validation: preserve the documented eight-group baseline, but compare
# additional k values, Ward clustering, and an MCA without license.
from sklearn.cluster import AgglomerativeClustering
from scipy.stats import spearmanr
rng=np.random.RandomState(42)
sample=rng.choice(len(a),size=min(2500,len(a)),replace=False)
extended=[]
for kk in range(2,13):
 model=KMeans(kk,n_init=20,random_state=42).fit(X)
 extended.append({'k':kk,'silhouette':silhouette_score(X[sample],model.labels_[sample]),
                  'inertia':model.inertia_})
pd.DataFrame(extended).to_csv(out/'extended_cluster_validation.csv',index=False)
ward=AgglomerativeClustering(n_clusters=k,linkage='ward').fit_predict(X[sample])
base_sample=km.labels_[sample]
reduced_cols=[col for col in cols if col!='License group']
ZZ=pd.get_dummies(a[reduced_cols].astype(str),prefix_sep=': ',dtype=float).to_numpy()
PP=ZZ/ZZ.sum(); rr=PP.sum(axis=1); cc=PP.sum(axis=0)
SS=(PP-rr[:,None]*cc[None,:])/np.sqrt(rr[:,None]*cc[None,:])
uu,ss,vvv=np.linalg.svd(SS,full_matrices=False)
ee=ss**2; dim2=max(2,int((ee>1/len(reduced_cols)).sum()))
XX=(uu*ss/np.sqrt(rr[:,None]))[:,:dim2]
without=KMeans(k,n_init=30,random_state=42).fit_predict(XX)
checks=pd.DataFrame([
 {'comparison':'Ward vs baseline (same 2,500 repositories)','adjusted_rand_index':adjusted_rand_score(base_sample,ward),'silhouette':silhouette_score(X[sample],ward),'n':len(sample)},
 {'comparison':'K-means baseline (sample)','adjusted_rand_index':1.0,'silhouette':silhouette_score(X[sample],base_sample),'n':len(sample)},
 {'comparison':'K-means excluding license vs baseline (all complete cases)','adjusted_rand_index':adjusted_rand_score(km.labels_,without),'silhouette':silhouette_score(XX[sample],without[sample]),'n':len(a)},
])
checks.to_csv(out/'sensitivity_checks.csv',index=False)
print('EXTENDED VALIDATION\n',pd.DataFrame(extended).to_string(index=False))
print('SENSITIVITY\n',checks.to_string(index=False),'\nReduced dimensions:',dim2)
print('Spearman likes vs downloads:',spearmanr(a.Number_of_likes,a.Number_of_downloads_30d).statistic)
# Show the wider search and the reported baseline.
fig,ax=plt.subplots(figsize=(7.2,3.5),layout='constrained')
v=pd.DataFrame(extended)
ax.plot(v.k,v.silhouette,'o-',color='#0072B2',label='K-means, same 2,500-point evaluation sample')
ax.axvline(k,ls='--',color='#D55E00',label=f'Reported baseline: k={k}')
ax.set_xticks(v.k);ax.set_ylim(0,max(.6,v.silhouette.max()+.05));ax.set_xlabel('Number of clusters (k)');ax.set_ylabel('Mean silhouette score');ax.legend(fontsize=9)
ax.set_title('Extended cluster-count sensitivity')
save(fig,'validation.png')
# Additional descriptive outputs and explicit missing-data audit.
year_rows=[]
for year,g in d.groupby('Year'):
 y={'year':year,'repositories':len(g),'mca_complete':sum(a.Year==year),
    'known_type':g.Experts.notna().sum(),'moe_count':g.Experts.eq('MoE').sum(),
    'known_architecture':g.Architecture.notna().sum(),'hybrid_count':g.Architecture.eq('Hybrid').sum(),
    'known_parameters':g.Number_of_Parameters.notna().sum(),'median_parameters_b':g.Number_of_Parameters.median()/1e9,
    'p90_parameters_b':g.Number_of_Parameters.quantile(.9)/1e9,'share_at_most_4b':g.Number_of_Parameters.le(4e9).sum()/g.Number_of_Parameters.notna().sum(),
    'known_context':g.Context_length.notna().sum(),'median_context':g.Context_length.median(),
    'multimodal_count':g.Task.eq('Multimodal').sum(),'known_task':g.Task.notna().sum()}
 year_rows.append(y)
year_stats=pd.DataFrame(year_rows);year_stats.to_csv(out/'year_summary.csv',index=False)
d.isna().sum().rename('missing_count').to_csv(out/'missing_values.csv',header=True)
fig,ax=plt.subplots(figsize=(7.2,3.4),layout='constrained')
ax.plot(year_stats.year,year_stats.median_context,marker='o',color='#0072B2',label='Median reported context length')
ax.set_yscale('log',base=2);ax.set_xticks(year_stats.year)
ax.set_yticks(year_stats.median_context,labels=[f'{x:,.0f}' for x in year_stats.median_context])
ax.set_ylabel('Context positions (log₂ scale)');ax.legend(fontsize=10);ax.set_title('Reported context length by repository creation year')
save(fig,'context.png')
