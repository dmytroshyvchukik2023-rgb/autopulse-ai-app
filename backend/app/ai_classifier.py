from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


TRAINING_DATA = [
    # Brakes
    ("педаль гальма провалюється і машина погано зупиняється", "brakes"),
    ("скрип і писк під час натискання на гальмо", "brakes"),
    ("б'є кермо при гальмуванні на швидкості", "brakes"),
    ("автомобіль тягне вбік при гальмуванні", "brakes"),
    ("гальмівна рідина кудись зникає і м'яка педаль", "brakes"),
    ("чути металевий скрегіт колодок коли гальмую", "brakes"),
    ("ручне гальмо не тримає на схилі", "brakes"),

    # Suspension
    ("стукіт в підвісці при проїзді ям і лежачих поліцейських", "suspension"),
    ("машину розгойдує на поворотах і на нерівностях", "suspension"),
    ("скрипить передня підвіска при повороті керма", "suspension"),
    ("гупає ззаду зліва на кочках", "suspension"),
    ("незрозумілий гул підшипника маточини на швидкості", "suspension"),
    ("автомобіль вібрує на швидкості вище 90 км год", "suspension"),
    ("люфт керма і стукіт в рульовій рейці", "suspension"),

    # Engine
    ("двигун троїть і плавають оберти на холостому ходу", "engine"),
    ("не заводиться двигун вранці або довго крутить стартер", "engine"),
    ("стукіт в моторі і падіння потужності", "engine"),
    ("зменшився рівень мастила і димить з вихлопної", "engine"),
    ("висока витрата палива і чорний дим", "engine"),
    ("машина глухне на світлофорі", "engine"),
    ("сторонній металевий шум під капотом", "engine"),

    # Transmission
    ("коробка передач пинається при перемиканні", "transmission"),
    ("не вмикається перша передача або задній хід", "transmission"),
    ("пробуксовує зчеплення при розгоні", "transmission"),
    ("шумить коробка передач на нейтральній передачі", "transmission"),
    ("витікає масло з під коробки", "transmission"),
    ("автомат зависає на одній передачі в аварійному режимі", "transmission"),
    ("вибиває передачу під час руху", "transmission"),

    # Electrics
    ("не працюють фари ближнього світла і поворотники", "electrics"),
    ("розряджається акумулятор за ніч", "electrics"),
    ("не горить панель приладів і магнітола", "electrics"),
    ("склопідйомники не реагують на кнопки", "electrics"),
    ("не працює кондиціонер і грубка", "electrics"),
    ("горить лампочка check engine та акумулятора", "electrics"),
    ("центральний замок не відкриває двері з ключа", "electrics"),

    # Tires
    ("спускає колесо за ніч повільно", "tires"),
    ("биття в колесо при їзді по трасі", "tires"),
    ("проткнув шину саморізом", "tires"),
    ("гума нерівномірно зносилася з одного боку", "tires"),
    ("шум і гул від шин під час руху", "tires"),
    ("погане зчеплення коліс на мокрій дорозі", "tires"),
    ("вібрація коліс при розгоні", "tires"),

    # Cooling
    ("кипить антифриз і температура двигуна зашкалює", "cooling"),
    ("калюжа зеленої рідини під капотом зранку", "cooling"),
    ("не вмикається вентилятор радіатора", "cooling"),
    ("пічка в салоні дує холодним повітрям", "cooling"),
    ("випаровується охолоджувальна рідина в бачку", "cooling"),
    ("патрубок радіатора злетів або тріснув", "cooling"),
    ("перегрів двигуна в затоці", "cooling"),
]


class CarIssueClassifier:
    def __init__(self):
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
            ("clf", LogisticRegression(max_iter=500, C=2.0))
        ])
        self._train()

    def _train(self):
        X = [item[0] for item in TRAINING_DATA]
        y = [item[1] for item in TRAINING_DATA]
        self.pipeline.fit(X, y)

    def predict(self, text: str) -> tuple[str, float]:
        if not text or not text.strip():
            return "engine", 0.5
        
        probas = self.pipeline.predict_proba([text])[0]
        classes = self.pipeline.classes_
        
        max_idx = probas.argmax()
        predicted_system = str(classes[max_idx])
        confidence = float(probas[max_idx])
        
        # Ensure confidence is within bounds
        confidence = max(0.1, min(0.99, confidence))
        return predicted_system, confidence


# Global classifier instance
classifier = CarIssueClassifier()
