from sklearn.decomposition import PCA


class PCAProcessor:


    @staticmethod
    def apply(
        X,
        components=0.95
    ):

        pca = PCA(
            n_components=components
        )


        X_pca = pca.fit_transform(
            X
        )


        print(
            "Original Features:",
            X.shape[1]
        )

        print(
            "Reduced Features:",
            X_pca.shape[1]
        )


        return X_pca, pca