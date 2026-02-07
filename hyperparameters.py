RandomForestClassifier(
    n_estimators=100,      # Balance accuracy vs. computation
    max_depth=10,          # Prevent overfitting
    random_state=42,       # Reproducibility
    min_samples_split=20,  # Regularization
    class_weight='balanced' # Handle class imbalance
)

GradientBoostingRegressor(
    n_estimators=100,
    max_depth=5,           # Shallower trees for regularization
    learning_rate=0.1,     # Conservative learning for stability
    random_state=42,
    subsample=0.8          # Stochastic gradient boosting
)

# Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, 
    test_size=0.2, 
    random_state=42,
    stratify=y  # Maintain class balance
)



