"""Strategy pattern for classifying calorie-goal comparisons."""
class CalorieStatusStrategy:
    def classify(self, total, target):
        raise NotImplementedError

class BelowTargetStrategy(CalorieStatusStrategy):
    def classify(self, total, target):
        return "below"

class AtTargetStrategy(CalorieStatusStrategy):
    def classify(self, total, target):
        return "at"

class AboveTargetStrategy(CalorieStatusStrategy):
    def classify(self, total, target):
        return "above"

def strategy_for(total, target):
    if round(total) == round(target):
        return AtTargetStrategy()
    if total < target:
        return BelowTargetStrategy()
    return AboveTargetStrategy()
