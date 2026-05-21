from app.schemas import MethodRequest, MethodResponse, OutcomeType


def select_method(req: MethodRequest) -> MethodResponse:
    warnings: list[str] = []
    assumption_checks = ["variable scale", "sample size", "missing values", "outliers", "independence"]
    robust_alternative: str | None = None
    effect_size = "report effect size and 95% confidence interval"

    if req.sample_size is not None and req.sample_size < 30:
        warnings.append("small sample: prefer exact/robust methods and report wide uncertainty")
    if req.outcome_type == OutcomeType.continuous and req.normality_assumed is False:
        warnings.append("non-normality assumed; prefer robust/nonparametric method")

    if req.outcome_type == OutcomeType.continuous:
        assumption_checks += ["normality", "variance equality where relevant"]
        if req.groups == 1:
            primary = "one-sample t-test" if req.normality_assumed else "Wilcoxon signed-rank or sign test"
            robust_alternative = "bootstrap CI; sign test if symmetry is doubtful"
            effect_size = "Cohen d versus reference value"
        elif req.groups == 2 and req.paired:
            primary = "paired t-test" if req.normality_assumed else "Wilcoxon signed-rank test"
            robust_alternative = "bootstrap CI on paired differences"
            effect_size = "paired Cohen d on differences"
        elif req.groups == 2:
            primary = "Welch t-test" if req.normality_assumed else "Mann-Whitney U test"
            robust_alternative = "permutation test; bootstrap CI for difference in medians"
            effect_size = "Cohen d plus Cliff delta"
        elif req.groups and req.groups > 2:
            primary = "ANOVA" if req.normality_assumed else "Kruskal-Wallis test"
            robust_alternative = "permutation ANOVA; post-hoc correction"
            effect_size = "eta squared or epsilon squared"
        else:
            primary = "descriptive statistics first; specify groups before inference"
            warnings.append("groups not specified for continuous outcome")
    elif req.outcome_type == OutcomeType.binary:
        primary = "binomial test for one proportion; chi-square/Fisher exact for groups; logistic regression for prediction"
        robust_alternative = "exact tests for small samples; calibrated logistic regression"
        effect_size = "risk difference, relative risk, odds ratio with CI"
        assumption_checks += ["expected cell counts", "base rate", "calibration"]
    elif req.outcome_type == OutcomeType.categorical:
        primary = "chi-square test of independence or Fisher exact test"
        robust_alternative = "exact test or permutation test when counts are sparse"
        effect_size = "Cramer's V"
        assumption_checks += ["expected cell counts"]
    elif req.outcome_type == OutcomeType.time_to_event:
        primary = "Kaplan-Meier with log-rank test; Cox proportional hazards for covariates"
        robust_alternative = "restricted mean survival time; competing risks if target and stop compete"
        effect_size = "hazard ratio or median time-to-event difference"
        assumption_checks += ["censoring mechanism", "proportional hazards if Cox model used"]
    else:
        primary = "DATA GAP: unsupported outcome type"
        warnings.append("unsupported outcome type")

    return MethodResponse(
        recommended_primary_method=primary,
        robust_alternative=robust_alternative,
        required_assumption_checks=assumption_checks,
        effect_size_recommendation=effect_size,
        warnings=warnings,
    )
