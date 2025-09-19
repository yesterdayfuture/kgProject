
'''

pip install umap-learn matplotlib scikit-learn ✅
'''


import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.decomposition import KernelPCA
from sklearn.decomposition import FastICA
from sklearn.random_projection import GaussianRandomProjection
from sklearn.manifold import TSNE
from sklearn.manifold import MDS
import umap

# 随机种子保证复现
rng = np.random.RandomState(42)

def getPCA(X, n_components=2):
    # 创建PCA模型，降到2维
    pca = PCA(n_components=n_components, random_state=rng)
    X_pca = pca.fit_transform(X)
    return X_pca

def getKernelPCA(X, n_components=2):
    # 使用相同的瑞士卷
    kpca = KernelPCA(n_components=n_components, kernel='rbf', gamma=0.04, random_state=rng)
    X_kpca = kpca.fit_transform(X)

    return X_kpca

def getTSNE(X, n_components=2):
    # 先降到50维PCA，去噪提速
    pca50 = PCA(n_components=50).fit_transform(X)

    tsne = TSNE(n_components=n_components, perplexity=30, learning_rate=200,
                random_state=rng, n_iter=1000)
    X_tsne = tsne.fit_transform(pca50)
    return X_tsne

def getUMAP(X, n_components=2):

    # 先降到50维PCA，去噪提速
    pca50 = PCA(n_components=50).fit_transform(X)
    reducer = umap.UMAP(n_components=n_components, n_neighbors=15, min_dist=0.1,
                        random_state=rng)
    X_umap = reducer.fit_transform(pca50)  # 复用 digits PCA50
    return X_umap



def getMDS(X, n_components=2):
    # 用 digits 的欧式距离
    mds = MDS(n_components=n_components, dissimilarity='euclidean', random_state=rng)
    X_mds = mds.fit_transform(X)
    return X_mds


def getGaussianRandomProjection(X, n_components=2):
    rp = GaussianRandomProjection(n_components=n_components, random_state=rng)
    X_rp = rp.fit_transform(X)
    return X_rp






