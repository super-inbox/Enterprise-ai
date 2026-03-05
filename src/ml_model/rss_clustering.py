import pandas as pd
import numpy as np
from datetime import datetime
import re
import html
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
from collections import Counter
import umap.umap_ as umap
from wordcloud import WordCloud
import os
import argparse

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)

class RSSClustering:
    def __init__(self, data_path, output_dir='clustering_results'):
        self.data_path = data_path
        self.output_dir = output_dir
        self.df = None
        self.vectorizer = None
        self.features = None
        self.clusters = None
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.cluster_report = []  # Store report lines
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)

    def load_data(self):
        """Load and preprocess the RSS feed data"""
        print("Loading data...")
        self.df = pd.read_csv(self.data_path, on_bad_lines='warn')
        
        # Convert pubDate to datetime
        self.df['pubDate'] = pd.to_datetime(self.df['pubDate'], errors='coerce')
        
        # Extract source domain from link
        self.df['source_domain'] = self.df['link'].apply(
            lambda x: re.sub(r'^https?://(www\.)?', '', x).split('/')[0] if pd.notna(x) else 'unknown'
        )
        
        print(f"Loaded {len(self.df)} articles")
        self.add_to_report(f"# RSS Feed Clustering Report\n")
        self.add_to_report(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.add_to_report(f"\n## Dataset Overview\n")
        self.add_to_report(f"- Total articles loaded: {len(self.df)}\n")
        
        return self.df

    def add_to_report(self, text):
        """Add text to the clustering report"""
        self.cluster_report.append(text)

    def preprocess_text(self, text):
        """Preprocess text data"""
        if not isinstance(text, str):
            return ""
            
        # Decode HTML entities
        text = html.unescape(text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', text)
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', '', text, re.I|re.A)
        
        # Tokenization
        tokens = word_tokenize(text.lower())
        
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                 if token not in self.stop_words and len(token) > 2]
        
        return ' '.join(tokens)

    def extract_features(self, max_features=5000):
        """Extract text features using TF-IDF"""
        print("Extracting features...")
        
        # Preprocess titles and summaries
        print("  Preprocessing text...")
        self.df['processed_text'] = (self.df['title'].fillna('') + ' ' + 
                                   self.df['summary'].fillna('')).apply(self.preprocess_text)
        
        # Filter out empty documents and store the mask
        valid_docs = self.df['processed_text'].str.len() > 5
        valid_texts = self.df.loc[valid_docs, 'processed_text']
        
        if not valid_docs.any():
            raise ValueError("No valid documents found after preprocessing")
        
        # Create TF-IDF features
        print("  Fitting TF-IDF vectorizer...")
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            ngram_range=(1, 2),
            min_df=3,
            max_df=0.9,
            stop_words='english'
        )
        
        self.features = self.vectorizer.fit_transform(valid_texts)
        print(f"  Extracted {self.features.shape[1]} features from {self.features.shape[0]} documents")
        
        self.add_to_report(f"- Valid documents after preprocessing: {self.features.shape[0]}\n")
        self.add_to_report(f"- Features extracted: {self.features.shape[1]}\n")
        
        # Update DataFrame to only include valid documents
        self.df = self.df[valid_docs].copy()
        
        return self.features

    def find_optimal_clusters(self, max_clusters=10):
        """Find the optimal number of clusters using the elbow method"""
        print("Finding optimal number of clusters...")
        inertias = []
        
        # Reduce dimensionality for faster computation
        pca = PCA(n_components=0.95, random_state=42)
        reduced_features = pca.fit_transform(self.features.toarray())
        
        for k in range(2, max_clusters + 1):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(reduced_features)
            inertias.append(kmeans.inertia_)
            
            # Calculate silhouette score
            if k > 1:
                score = silhouette_score(reduced_features, kmeans.labels_)
                print(f"Clusters: {k}, Inertia: {inertias[-1]:.2f}, Silhouette: {score:.3f}")
        
        # Plot elbow curve
        plt.figure(figsize=(10, 6))
        plt.plot(range(2, max_clusters + 1), inertias, 'bo-')
        plt.xlabel('Number of Clusters')
        plt.ylabel('Inertia')
        plt.title('Elbow Method For Optimal k')
        plt.savefig(os.path.join(self.output_dir, 'elbow_plot.png'))
        plt.close()
        
        # Return the optimal number of clusters (simple implementation - in practice, use more sophisticated methods)
        return max(2, min(10, len(inertias) - 1))

    def cluster_articles(self, n_clusters=None):
        """Cluster articles using K-means"""
        print("Clustering articles...")
        
        if n_clusters is None:
            n_clusters = min(10, max(2, int(np.sqrt(len(self.df) / 2))))  # Heuristic for reasonable cluster count
            print(f"  Using {n_clusters} clusters based on data size")
        
        self.add_to_report(f"\n## Clustering Configuration\n")
        self.add_to_report(f"- Algorithm: K-Means\n")
        self.add_to_report(f"- Number of clusters: {n_clusters}\n")
        
        try:
            # Reduce dimensionality
            print("  Reducing dimensionality with PCA...")
            pca = PCA(n_components=min(100, self.features.shape[1] - 1), random_state=42)
            reduced_features = pca.fit_transform(self.features.toarray())
            
            # Scale the reduced features
            scaler = StandardScaler()
            scaled_features = scaler.fit_transform(reduced_features)
            
            # Apply K-means with better initialization
            print(f"  Running K-means with {n_clusters} clusters...")
            kmeans = KMeans(
                n_clusters=n_clusters,
                random_state=42,
                n_init=10,
                max_iter=300,
                tol=1e-4,
                verbose=1
            )
            
            # Only assign clusters to valid documents
            valid_docs = self.df['processed_text'].str.len() > 5
            self.df['cluster'] = -1  # Initialize all to -1 (noise/outlier)
            self.df.loc[valid_docs, 'cluster'] = kmeans.fit_predict(scaled_features)
            self.clusters = self.df['cluster'].values
            
            # Calculate cluster sizes and statistics
            cluster_sizes = self.df['cluster'].value_counts().sort_index()
            print("\nCluster Sizes:")
            print(cluster_sizes)
            
            self.add_to_report(f"\n## Cluster Sizes\n")
            for cluster_id, size in cluster_sizes.items():
                self.add_to_report(f"- Cluster {cluster_id}: {size} articles\n")
            
            # Calculate silhouette score if not too many clusters
            if 1 < n_clusters < min(100, len(self.df) - 1):
                try:
                    sample_size = min(1000, len(scaled_features))
                    if sample_size > n_clusters + 1:
                        sample_indices = np.random.choice(len(scaled_features), sample_size, replace=False)
                        sample_features = scaled_features[sample_indices]
                        sample_labels = self.df.loc[valid_docs, 'cluster'].iloc[sample_indices].values
                        
                        if len(np.unique(sample_labels)) > 1:  # Need at least 2 clusters with samples
                            score = silhouette_score(sample_features, sample_labels)
                            print(f"  Silhouette Score: {score:.3f}")
                            self.add_to_report(f"- Silhouette Score: {score:.3f}\n")
                except Exception as e:
                    print(f"  Could not calculate silhouette score: {str(e)}")
            
            return self.df
            
        except Exception as e:
            print(f"Error during clustering: {str(e)}")
            raise

    def visualize_with_pca(self):
        """Fallback visualization using PCA when UMAP fails"""
        print("  Falling back to PCA visualization...")
        
        if not hasattr(self, 'features') or self.features is None:
            print("  No features available for visualization")
            return
            
        if 'cluster' not in self.df.columns:
            print("  No cluster assignments found")
            return
            
        # Only use valid clusters (non-negative)
        valid_clusters = self.df['cluster'] != -1
        if not valid_clusters.any():
            print("  No valid clusters to visualize")
            return
            
        # Convert boolean Series to numpy array for sparse matrix indexing
        valid_features = self.features[valid_clusters.values]
        cluster_labels = self.df.loc[valid_clusters, 'cluster']
        
        if valid_features.shape[0] == 0:
            print("  No valid documents to visualize")
            return
            
        try:
            # Reduce to 2D using PCA
            pca = PCA(n_components=2, random_state=42)
            embedding = pca.fit_transform(valid_features.toarray())
            
            # Create scatter plot
            plt.figure(figsize=(12, 10))
            
            # Create a colormap with enough distinct colors
            n_clusters = cluster_labels.nunique()
            cmap = plt.cm.get_cmap('Spectral', n_clusters)
            
            # Plot each cluster separately to ensure all are visible
            for i, cluster_id in enumerate(sorted(cluster_labels.unique())):
                mask = cluster_labels == cluster_id
                plt.scatter(
                    embedding[mask, 0], 
                    embedding[mask, 1],
                    c=[cmap(i / max(1, n_clusters - 1))],  # Normalize to [0,1]
                    label=f'Cluster {cluster_id}',
                    s=10,
                    alpha=0.6
                )
            
            plt.colorbar(plt.cm.ScalarMappable(
                cmap=cmap,
                norm=plt.Normalize(vmin=0, vmax=cluster_labels.max())
            ), label='Cluster')
            
            plt.title('PCA Projection of Article Clusters (Fallback)')
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
            
            output_path = os.path.join(self.output_dir, 'cluster_visualization_pca.png')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"  Saved PCA visualization to {output_path}")
            
        except Exception as e:
            print(f"  Error during PCA visualization: {str(e)}")
    
    def visualize_clusters(self):
        """Visualize clusters using UMAP"""
        print("Visualizing clusters...")
        
        if not hasattr(self, 'features') or self.features is None:
            raise ValueError("No features available for visualization")
        
        if 'cluster' not in self.df.columns:
            raise ValueError("No cluster assignments found. Run cluster_articles() first.")
        
        # Ensure we have the same number of rows in features and df
        if self.features.shape[0] != len(self.df):
            raise ValueError(f"Mismatch between features ({self.features.shape[0]}) and DataFrame ({len(self.df)}). "
                           "Make sure to run extract_features() before clustering.")
        
        # Only use valid clusters (non-negative)
        valid_clusters = self.df['cluster'] != -1
        if not valid_clusters.any():
            print("  No valid clusters to visualize")
            return
        
        # Convert boolean Series to numpy array for sparse matrix indexing
        valid_features = self.features[valid_clusters.values]
        cluster_labels = self.df.loc[valid_clusters, 'cluster']
        
        if valid_features.shape[0] == 0:
            print("  No valid documents to visualize")
            return
        
        # Reduce to 2D using UMAP
        print("  Running UMAP...")
        try:
            reducer = umap.UMAP(
                n_neighbors=min(15, valid_features.shape[0] - 1),
                min_dist=0.1,
                metric='cosine',
                random_state=42
            )
            embedding = reducer.fit_transform(valid_features)
            
            # Create scatter plot
            plt.figure(figsize=(12, 10))
            
            # Create a colormap with enough distinct colors
            n_clusters = cluster_labels.nunique()
            cmap = plt.cm.get_cmap('Spectral', n_clusters)
            
            # Plot each cluster separately to ensure all are visible
            for i, cluster_id in enumerate(sorted(cluster_labels.unique())):
                mask = cluster_labels == cluster_id
                plt.scatter(
                    embedding[mask, 0], 
                    embedding[mask, 1],
                    c=[cmap(i / max(1, n_clusters - 1))],  # Normalize to [0,1]
                    label=f'Cluster {cluster_id}',
                    s=10,
                    alpha=0.6
                )
            
            plt.colorbar(plt.cm.ScalarMappable(
                cmap=cmap,
                norm=plt.Normalize(vmin=0, vmax=cluster_labels.max())
            ), label='Cluster')
            
            plt.title('UMAP Projection of Article Clusters')
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
            
            output_path = os.path.join(self.output_dir, 'cluster_visualization.png')
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"  Saved cluster visualization to {output_path}")
            
        except Exception as e:
            print(f"  Error during UMAP visualization: {str(e)}")
            # Fall back to PCA if UMAP fails
            self.visualize_with_pca()

    def analyze_clusters(self):
        """Analyze and describe each cluster"""
        print("Analyzing clusters...")
        
        self.add_to_report(f"\n## Detailed Cluster Analysis\n")
        
        # Get top terms per cluster
        feature_names = np.array(self.vectorizer.get_feature_names_out())
        cluster_terms = {}
        
        # Sort clusters by size (descending)
        cluster_sizes = self.df['cluster'].value_counts()
        
        for cluster_num in cluster_sizes.index:
            # Get indices of articles in this cluster
            cluster_indices = self.df[self.df['cluster'] == cluster_num].index
            cluster_size = len(cluster_indices)
            
            self.add_to_report(f"\n### Cluster {cluster_num}\n")
            self.add_to_report(f"**Size:** {cluster_size} articles\n\n")
            
            # Skip very small clusters for analysis
            if cluster_size < 3:
                print(f"\nCluster {cluster_num} - {cluster_size} articles (too small for detailed analysis)")
                self.add_to_report(f"*Too small for detailed analysis*\n")
                continue
            
            try:
                # Get mean TF-IDF scores for terms in this cluster
                cluster_features = self.features[cluster_indices]
                mean_tfidf = np.asarray(cluster_features.mean(axis=0)).flatten()
                
                # Get top terms (filter out very short terms)
                top_terms_idx = mean_tfidf.argsort()[-20:][::-1]  # Get more terms to filter
                top_terms = [term for term in feature_names[top_terms_idx] if len(term) > 2][:10]  # Filter and take top 10
                
                if not top_terms:
                    print(f"\nCluster {cluster_num} - {cluster_size} articles")
                    print("  No meaningful terms found after filtering")
                    self.add_to_report(f"**Top Terms:** No meaningful terms found\n\n")
                    continue
                    
                cluster_terms[cluster_num] = top_terms
                
                print(f"\nCluster {cluster_num} - {cluster_size} articles")
                print("Top terms:", ", ".join(top_terms))
                
                self.add_to_report(f"**Top Terms:** {', '.join(top_terms)}\n\n")
                
                # Show sample titles
                sample_titles = self.df[self.df['cluster'] == cluster_num]['title'].head(5).tolist()
                sample_titles = [str(t) for t in sample_titles if pd.notna(t) and str(t).strip()]  # Filter out None/NaN/empty
                
                if sample_titles:
                    print("Sample titles:")
                    self.add_to_report(f"**Sample Articles:**\n")
                    for j, title in enumerate(sample_titles[:5], 1):  # Show max 5 titles
                        clean_title = re.sub(r'\s+', ' ', str(title).strip())
                        display_title = clean_title[:120] + ('...' if len(clean_title) > 120 else '')
                        print(f"  {j}. {display_title}")
                        self.add_to_report(f"{j}. {clean_title}\n")
                else:
                    print("  No valid titles found")
                    self.add_to_report(f"*No valid titles found*\n")
                
                self.add_to_report(f"\n")
                
                # Create word cloud if we have terms
                if top_terms:
                    self.generate_wordcloud(cluster_num, top_terms)
                
            except Exception as e:
                print(f"\nError analyzing cluster {cluster_num}: {str(e)}")
                self.add_to_report(f"*Error analyzing cluster: {str(e)}*\n\n")
                continue
        
        return cluster_terms

    def generate_wordcloud(self, cluster_num, terms, max_words=50):
        """Generate a word cloud for a cluster"""
        try:
            text = ' '.join(terms[:max_words])
            if not text.strip():
                print(f"  Warning: No terms to generate word cloud for cluster {cluster_num}")
                return
                
            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='white',
                max_words=max_words
            ).generate(text)
            
            plt.figure(figsize=(10, 5))
            # Handle different wordcloud versions
            try:
                plt.imshow(wordcloud, interpolation='bilinear')
            except TypeError:
                # Fallback for older wordcloud versions
                plt.imshow(wordcloud.to_array())
                
            plt.axis('off')
            plt.title(f'Word Cloud for Cluster {cluster_num}')
            output_path = os.path.join(self.output_dir, f'wordcloud_cluster_{cluster_num}.png')
            plt.savefig(output_path)
            plt.close()
            print(f"  Saved word cloud to {output_path}")
        except Exception as e:
            print(f"  Error generating word cloud for cluster {cluster_num}: {str(e)}")

    def analyze_sources(self):
        """Analyze sources distribution across clusters"""
        print("\nAnalyzing source distribution...")
        
        self.add_to_report(f"\n## Source Distribution Analysis\n")
        
        # Get top sources per cluster
        cluster_sources = self.df.groupby(['cluster', 'source_domain']).size().unstack(fill_value=0)
        
        # Get top 5 sources per cluster
        top_sources = {}
        for cluster in sorted(self.df['cluster'].unique()):
            top_sources[cluster] = cluster_sources.loc[cluster].nlargest(5)
            
            self.add_to_report(f"\n### Cluster {cluster} - Top Sources\n")
            for source, count in top_sources[cluster].items():
                self.add_to_report(f"- {source}: {count} articles\n")
        
        print("\nTop sources per cluster:")
        for cluster, sources in top_sources.items():
            print(f"\nCluster {cluster} top sources:")
            print(sources)
        
        return top_sources

    def save_results(self):
        """Save clustering results"""
        # Save cluster assignments
        output_file = os.path.join(self.output_dir, 'clustered_articles.csv')
        self.df.to_csv(output_file, index=False)
        print(f"\nResults saved to {output_file}")
        
        # Save the clustering report
        report_file = os.path.join(self.output_dir, 'clustering_report.md')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(''.join(self.cluster_report))
        print(f"Clustering report saved to {report_file}")
        
        # Also save as txt for easier reading
        report_txt_file = os.path.join(self.output_dir, 'clustering_report.txt')
        with open(report_txt_file, 'w', encoding='utf-8') as f:
            # Remove markdown formatting for txt version
            txt_content = ''.join(self.cluster_report)
            txt_content = re.sub(r'#+\s+', '', txt_content)  # Remove headers
            txt_content = re.sub(r'\*\*([^*]+)\*\*', r'\1', txt_content)  # Remove bold
            txt_content = re.sub(r'\*([^*]+)\*', r'\1', txt_content)  # Remove italic
            f.write(txt_content)
        print(f"Clustering report (text) saved to {report_txt_file}")

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Cluster RSS feed articles')
    parser.add_argument('--input', type=str, required=True,
                       help='Path to the input CSV file')
    parser.add_argument('--clusters', type=int, default=None,
                       help='Number of clusters (default: auto-detect)')
    parser.add_argument('--output', type=str, default='clustering_results',
                       help='Output directory for results')
    
    args = parser.parse_args()
    
    # Initialize and run clustering
    clusterer = RSSClustering(args.input, args.output)
    clusterer.load_data()
    clusterer.extract_features()
    clusterer.cluster_articles(args.clusters)
    clusterer.visualize_clusters()
    clusterer.analyze_clusters()
    clusterer.analyze_sources()
    clusterer.save_results()

if __name__ == "__main__":
    main()