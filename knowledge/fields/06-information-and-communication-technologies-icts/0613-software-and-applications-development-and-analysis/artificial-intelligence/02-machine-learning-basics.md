---
title: Machine learning basics
subject: 0613/artificial-intelligence
order: 2
levels: [3, 6]
sources: [d2l, wikipedia-en]
further_reading: [murphy-pml, artint-3e, mit-ocw]
---
# Machine learning basics

Machine learning (ML) is the branch of AI in which a computer improves at a task by learning from examples instead of following rules a person wrote. Almost every modern AI system, from spam filters to the language model inside Aidal, is trained this way. This lesson covers the three main kinds of learning, why data is split into training, validation and test sets, what a loss function is, how gradient descent tunes a model, why models overfit and how regularisation helps, and how to measure whether a model is any good. It ends with a full worked linear regression, done by hand and checked by computer.

## What "learning from data" means

A machine learning problem has four ingredients:

- **Data**: a collection of examples. Each example is described by **features** (inputs), for instance a house's floor area and number of rooms.
- **A model**: a formula or program with adjustable numbers called **parameters** (or weights). A straight line `y = w·x + b` is a model with two parameters, `w` (slope) and `b` (intercept).
- **A loss function**: a number that says how wrong the model's predictions are. Lower is better.
- **An optimiser**: an algorithm that changes the parameters to make the loss smaller.

"Training" means running the optimiser on the data until the loss stops improving. The aim is not to memorise the training examples but to **generalise**: to make good predictions on new examples the model has never seen. Everything in this lesson serves that aim.

## Three kinds of learning

**Supervised learning.** Every training example comes with the correct answer, called the **label** or target. The model learns a mapping from features to labels.
- **Regression**: the label is a number. Predict a house price from its size; predict tomorrow's temperature.
- **Classification**: the label is a category. Is this email spam or not? Which digit is in this image?

**Unsupervised learning.** The examples have no labels. The model looks for structure on its own.
- **Clustering** groups similar examples, for instance customers with similar buying habits (k-means is a classic method).
- **Dimensionality reduction** compresses many features into a few that keep most of the information (principal component analysis, PCA, is a classic method), which helps with visualising data.

**Reinforcement learning (RL).** An **agent** acts in an **environment**, receives **rewards** (or penalties), and learns a **policy**, a rule for choosing actions, that maximises total reward over time. Nobody tells it the right action; it must explore, and rewards may come long after the actions that earned them. RL trained AlphaGo, and a version of it (RLHF, lesson 4) helps make chat models more helpful.

A fourth label you will meet is **self-supervised learning**. The labels are made automatically from the data itself. A language model is shown text and asked to predict the next word; the "label" is simply the word that really came next. This lets models learn from huge amounts of unlabelled text. Technically it is supervised learning with free labels.

| Kind | Data | Goal | Example |
|---|---|---|---|
| Supervised | Inputs with labels | Predict labels for new inputs | Spam filter |
| Unsupervised | Inputs only | Find structure | Customer groups |
| Reinforcement | Actions and rewards | Maximise long-run reward | Game-playing agent |
| Self-supervised | Raw data, labels made from it | Learn general patterns | Next-word prediction |

## Training, validation and test sets

If you judge a model on the same examples it trained on, it can score perfectly by memorising them and still fail on anything new. So data is split into three parts:

1. **Training set** (often around 70 to 80 percent): used to fit the parameters.
2. **Validation set** (often 10 to 15 percent): used to make choices about the model, such as how complex it should be, how long to train, or what learning rate to use. These settings, which are chosen rather than learned, are called **hyperparameters**.
3. **Test set** (often 10 to 15 percent): kept locked away and used once, at the end, to estimate how the final model will do on new data.

Why both? Each decision made with the validation score tunes the model a little towards that set, so its score becomes optimistic. The untouched test set stays honest.

When data is scarce, **k-fold cross-validation** helps: split the data into k parts (say 5), train on four and validate on the fifth, rotate five times, and average the scores.

Watch for **data leakage**, when information from the test set sneaks into training: the same patient's scans in both sets, a feature that secretly contains the answer, or training on the future to predict the past. Leakage makes a model look far better than it is.

## Loss functions

The loss turns "how wrong is the model?" into a single number.

**Mean squared error (MSE)**, for regression. For each example, take the error (prediction minus true value), square it, and average over all n examples:

`MSE = (1/n) · Σ (ŷᵢ − yᵢ)²`

Squaring makes all errors positive and punishes big errors much more than small ones: an error of 2 costs 4, an error of 10 costs 100. If occasional huge errors are acceptable, **mean absolute error (MAE)**, the average of |ŷ − y|, is less sensitive to outliers.

**Cross-entropy (log loss)**, for classification. The model outputs a probability for the correct class, p, and the loss is `−ln(p)`.
- If the model gives the right class probability 0.9, the loss is −ln(0.9) ≈ 0.105.
- At 0.6 the loss is about 0.511.
- At 0.1 (confidently wrong) the loss is about 2.303.

Cross-entropy rewards being confident and right, and heavily punishes being confident and wrong. Language models are trained with exactly this loss on each next token.

## Gradient descent

Most models have far too many parameters to find the best values by trial. **Gradient descent** finds them by repeatedly taking small steps downhill on the loss.

Picture the loss as a landscape: position is the parameter values, height is the loss. The **gradient** (the vector of partial derivatives of the loss with respect to each parameter) points uphill most steeply, so we step the opposite way:

`new parameter = old parameter − η × (gradient of loss with respect to that parameter)`

The step size η (eta) is the **learning rate**, a hyperparameter.
- Too small: training is very slow.
- Too large: steps overshoot the bottom, and the loss can bounce around or blow up.

For the line `ŷ = w·x + b` with MSE loss, calculus gives:

`∂MSE/∂w = (2/n) · Σ (ŷᵢ − yᵢ) · xᵢ`
`∂MSE/∂b = (2/n) · Σ (ŷᵢ − yᵢ)`

Computing the gradient over millions of examples at every step is expensive, so **stochastic gradient descent (SGD)** estimates it from a small random **mini-batch** (say 32 examples). The estimate is noisy but cheap. One pass through the whole training set is called an **epoch**. Popular variations such as momentum and Adam adjust the step for each parameter automatically.

For a straight line with MSE the loss landscape is a single bowl with one best answer. For neural networks it is bumpy, and gradient descent works well in practice without guaranteeing the very best solution.

## Overfitting, underfitting and regularisation

A model can fail in two opposite ways:

- **Underfitting**: the model is too simple to capture the pattern. A straight line through data that clearly curves has high error on both training and test data. This is high **bias**.
- **Overfitting**: the model is so flexible that it fits the noise in the training data. A wiggly curve through every training point has tiny training error but large test error. This is high **variance**.

The sign of overfitting is a gap: training loss keeps falling while validation loss stops falling and starts to rise. The usual cures:

- **More data**: harder to memorise, easier to see the true pattern.
- **A simpler model**: fewer parameters or features.
- **Regularisation**: add a penalty for complexity to the loss. **L2 regularisation** (ridge, weight decay) adds `λ · Σ w²`, pushing weights to be small. **L1 regularisation** (lasso) adds `λ · Σ |w|`, which tends to set some weights exactly to zero, dropping useless features. The strength λ is a hyperparameter chosen on the validation set.
- **Early stopping**: stop training when validation loss stops improving.
- **Dropout** (for neural networks): randomly switch off some units during training so the network cannot rely on any single one.

| | Training error | Validation error | Fix |
|---|---|---|---|
| Underfitting | High | High | More flexible model, better features, train longer |
| Good fit | Low | Low, close to training | Keep |
| Overfitting | Very low | Much higher | More data, regularisation, simpler model, early stopping |

## Evaluating models

**For regression**, report MSE or its square root (RMSE, in the same units as the target), MAE, and **R²**, the fraction of the variation in y that the model explains: `R² = 1 − (sum of squared residuals) / (sum of squared deviations of y from its mean)`. R² = 1 is perfect; R² = 0 means no better than always predicting the mean.

**For classification**, start with the **confusion matrix**. For a yes/no task:

| | Predicted yes | Predicted no |
|---|---|---|
| **Actually yes** | True positive (TP) | False negative (FN) |
| **Actually no** | False positive (FP) | True negative (TN) |

From it:
- **Accuracy** = (TP + TN) / total: the share of all predictions that are right.
- **Precision** = TP / (TP + FP): of the cases flagged yes, how many really are yes.
- **Recall** (sensitivity) = TP / (TP + FN): of the real yes cases, how many were caught.
- **F1 score** = 2 · precision · recall / (precision + recall): one number balancing both.

Which matters depends on the cost of each mistake. A disease-screening test needs high recall (missing a sick patient is serious); a spam filter needs high precision (losing a real email to the spam folder is annoying). Accuracy alone is misleading when one class is rare, as the worked example shows.

## Worked examples

**Example 1: linear regression by hand.**

Five students report hours of study (x) and a quiz score out of 10 (y): (1, 2), (2, 4), (3, 5), (4, 4), (5, 5). Fit the line ŷ = w·x + b that minimises MSE.

1. Means: x̄ = (1+2+3+4+5)/5 = 3; ȳ = (2+4+5+4+5)/5 = 20/5 = 4.
2. Deviations from the mean: x − x̄ = −2, −1, 0, 1, 2; y − ȳ = −2, 0, 1, 0, 1.
3. Products (x − x̄)(y − ȳ): 4, 0, 0, 0, 2. Sum = 6.
4. Squares (x − x̄)²: 4, 1, 0, 1, 4. Sum = 10.
5. Least-squares slope: w = 6 / 10 = 0.6.
6. Intercept: b = ȳ − w·x̄ = 4 − 0.6 × 3 = 2.2.

The fitted line is ŷ = 0.6x + 2.2. Each extra hour of study adds about 0.6 points in this tiny dataset.

Check the fit:

| x | y | ŷ = 0.6x + 2.2 | error y − ŷ | squared |
|---|---|---|---|---|
| 1 | 2 | 2.8 | −0.8 | 0.64 |
| 2 | 4 | 3.4 | 0.6 | 0.36 |
| 3 | 5 | 4.0 | 1.0 | 1.00 |
| 4 | 4 | 4.6 | −0.6 | 0.36 |
| 5 | 5 | 5.2 | −0.2 | 0.04 |

Sum of squared errors = 2.40, so MSE = 2.40 / 5 = 0.48. The total squared deviation of y from its mean is 4 + 0 + 1 + 0 + 1 = 6, so R² = 1 − 2.40/6 = 0.6: the line explains 60 percent of the variation in scores. The prediction for 6 hours is 0.6 × 6 + 2.2 = 5.8. Be careful about trusting it far outside the data: the line would predict 8.2 for 10 hours and over 10 points for 14 hours, which is impossible on a 10-point quiz.

**Example 2: three steps of gradient descent on the same data.**

Start at w = 0, b = 0, with learning rate η = 0.05.

- Step 1. Every prediction is 0, so errors ŷ − y are −2, −4, −5, −4, −5. MSE = (4+16+25+16+25)/5 = 86/5 = 17.2. Gradient for w: (2/5) × Σ(error × x) = (2/5) × (−2 −8 −15 −16 −25) = (2/5) × (−66) = −26.4. Gradient for b: (2/5) × (−20) = −8. Update: w = 0 − 0.05 × (−26.4) = 1.32; b = 0 − 0.05 × (−8) = 0.4.
- Step 2. With w = 1.32, b = 0.4, MSE ≈ 1.646. Gradients ≈ 5.04 (for w) and 0.72 (for b). Update: w ≈ 1.068, b ≈ 0.364.
- Step 3. MSE ≈ 1.105. After this update w ≈ 1.104, b ≈ 0.407, and MSE ≈ 1.067.

The loss falls quickly from 17.2 to about 1.07. Notice that w has jumped well past its final value of 0.6 while b is still far below 2.2; over many more steps w drifts down and b rises. Running 5,000 steps lands on w = 0.6, b = 2.2, the same answer as the formula. (All numbers checked by computer.)

**Example 3: why accuracy can mislead.**

A screening model is tested on 1,000 people, 60 of whom have a condition. Results: TP = 40, FN = 20, FP = 10, TN = 930.

- Accuracy = (40 + 930) / 1,000 = 0.97.
- Precision = 40 / (40 + 10) = 0.80.
- Recall = 40 / (40 + 20) ≈ 0.667.
- F1 = 2 × 0.8 × 0.667 / (0.8 + 0.667) ≈ 0.727.

Now compare a useless model that says "no" to everyone: it is right for all 940 healthy people, so its accuracy is 0.94, nearly as high, yet its recall is 0. The real model misses one in three sick people, which accuracy hides and recall reveals.

## Common mistakes

- Evaluating on the training data, or tuning hyperparameters on the test set. Both give falsely optimistic scores.
- Letting information leak between splits, for example the same person or the same document appearing in both training and test data.
- Reporting only accuracy on imbalanced data. Always look at the confusion matrix, precision and recall.
- Setting the learning rate too high and concluding "the model doesn't work" when the loss explodes.
- Forgetting to scale features. If one feature is in metres and another in millimetres, gradient descent zigzags slowly; standardising features to similar ranges helps.
- Extrapolating far outside the range of the training data.

## Key terms

- **Feature**: an input variable describing an example.
- **Label (target)**: the correct output for an example in supervised learning.
- **Parameter (weight)**: a number inside the model that training adjusts.
- **Hyperparameter**: a setting chosen before or around training, such as the learning rate or regularisation strength.
- **Loss function**: a measure of how wrong the model's predictions are.
- **Gradient descent**: repeatedly moving parameters a small step against the gradient of the loss.
- **Learning rate**: the size of each gradient descent step.
- **Epoch**: one full pass through the training data.
- **Overfitting**: fitting the training data's noise, so the model does worse on new data.
- **Regularisation**: techniques, such as a weight penalty, that discourage overly complex models.
- **Validation set**: data used to choose hyperparameters and compare models.
- **Test set**: data held back for one final, honest evaluation.
- **Precision / recall**: the share of predicted positives that are right / the share of real positives that are found.

## Check yourself

1. A model labels photos as "cat" or "dog" after training on labelled photos. Which kind of learning is this, and is it regression or classification?
Answer: Supervised learning; classification, because the label is a category.

2. Why do we need a separate test set if we already have a validation set?
Answer: Choices made using the validation set tune the model towards it, making its score optimistic; the untouched test set gives an unbiased final estimate.

3. A model predicts the correct class with probability 0.1. What is its cross-entropy loss for that example?
Answer: −ln(0.1) ≈ 2.303.

4. Training loss keeps going down but validation loss has started going up. What is happening and name two remedies.
Answer: Overfitting. Remedies include early stopping, regularisation (L2 or L1), more data, a simpler model or dropout.

5. For the line ŷ = 0.6x + 2.2, what is the prediction when x = 4, and what is the error if the true value is 4?
Answer: ŷ = 0.6 × 4 + 2.2 = 4.6; the error y − ŷ = 4 − 4.6 = −0.6.

6. A spam filter flags 50 emails as spam; 45 really are spam. There were 90 spam emails in total. What are its precision and recall?
Answer: Precision = 45/50 = 0.9; recall = 45/90 = 0.5.

7. What happens if the learning rate is far too large?
Answer: Steps overshoot the minimum, so the loss bounces around or grows instead of falling.

8. What is the difference between L1 and L2 regularisation in effect?
Answer: L2 shrinks all weights towards zero smoothly; L1 tends to push some weights exactly to zero, removing those features.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on linear regression, gradient descent, generalisation and weight decay, with runnable code.
- [Kevin Murphy, Probabilistic Machine Learning](https://probml.github.io/pml-book/): the introductory volume covers loss functions, regularisation and evaluation with full mathematics.
- [Poole and Mackworth, Artificial Intelligence: Foundations of Computational Agents, 3e](https://artint.info): the chapter on supervised learning and the chapter on reinforcement learning.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory machine learning courses with lecture notes and exercises.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Precision and recall", "Cross-validation (statistics)" and "Overfitting".
