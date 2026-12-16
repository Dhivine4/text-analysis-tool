from random_username.generate import generate_username
import re
import nltk, json
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import wordnet, stopwords
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from wordcloud import WordCloud
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
nltk.download('vader_lexicon')
word_lemmatizer = WordNetLemmatizer()
stopWords = set(stopwords.words('english'))
sentimentAnalyser = SentimentIntensityAnalyzer()




# welcome user 
def welcomeUser () :
    print("Welcome to my text analyis tool. I will mine and analyse a body of text from a file you give me")

#  get username

def getUserName():
    # Maximum attempts before assigning a random username
    attempts = 0
    maximumAttempts = 3

    while attempts < maximumAttempts:
        inputPrompt = ""
        if attempts == 0:
            inputPrompt = "\nTo begin, please enter your username: "
        else:
            inputPrompt = "\ntry again: "
        nameFromInput = input(inputPrompt)

        # validate username
        if len(nameFromInput) > 4 and nameFromInput.isidentifier():
            return nameFromInput

        else:
            print(
                "Your username must be at least 5 characters long, "
                "alphanumeric only (a-z/A-Z/0-9/_), have no space, "
                "and cannot start with a number"
            )

            attempts += 1

    # Assign a random username after 3 failed attempts
    nameFromInput = generate_username()[0]
    print("you have exhausted " + str(attempts) + " attempts at creating a username so, \nAssigning new username: " + nameFromInput)

    return nameFromInput

# print welcome message 
def welcomeMessage (name) :
    print("hello, ", name)

#get text from file
def getArticle ():
    f = open("files/article.txt","r")
    rawText = f.read()
    f.close()
    # replace spaces to empty spaces so we dont have a patagraph in our text
    return rawText.replace("\n", "").replace("\r", "")

#extract sentences 
def tokenizeSentences(rawText):
    return sent_tokenize(rawText)

#extract words from list of sentences
def tokenizeWords (sentences):
    words = []
    for sentence in sentences:
        words.extend(word_tokenize(sentence))
    return words

# get key sentences based on search patterns of key words
def extractKeySen (sentences, searchPattern):
    matchedSen = []
    for sentence in sentences:
        #if sentences matches patterns add to matchedSen
        if re.search(searchPattern, sentence.lower()):
            matchedSen.append(sentence)
    return matchedSen

#getting the total words per sentence excluding punctuations
def getWordsPerSentences(sentences):
    totalWords = 0
    for sentence in sentences:
        totalWords += len(sentence.split(" "))
    return totalWords / len(sentences)

#convert part of speech from pos_tag() function 
# into wordnet compatible pos tag
posToWordnetTag = {
    "J": wordnet.ADJ,
    "V": wordnet.VERB,
    "N": wordnet.NOUN,
    "R": wordnet.ADV 
}

def treebankPosToWordnetPos(partOfSpeech):
    posFirstChar = partOfSpeech[0]
    if posFirstChar in posToWordnetTag:
        return posToWordnetTag[posFirstChar]
    return wordnet.NOUN

#filter raw list (words, POS) tuple to a list of strings
# that only include valid english word
def cleanseWordList (posTaggedWordTuples):
    cleanseWords = []
    invalidWordPattern = "[^a-zA-z-+]"
    for posTaggedWordTuple in posTaggedWordTuples:
        word = posTaggedWordTuple[0]
        pos = posTaggedWordTuple[1]
        cleanseWord = word.replace(".", "").lower()
        if not (re.search(invalidWordPattern, cleanseWord)) and len(word) > 1 and cleanseWord not in stopWords:
            cleanseWords.append(word_lemmatizer.lemmatize(cleanseWord, treebankPosToWordnetPos(pos)))
    return cleanseWords
    
  
# Geting user details 
welcomeUser()
userName = getUserName()
welcomeMessage(userName)

#Extract and tokenize Text
articleTextRaw = getArticle()
articleSentences = tokenizeSentences(articleTextRaw)
articleWord = tokenizeWords(articleSentences)

#analysing Sentences 
searchPattern = "[0-9]|[%$£€]|investor|market|stock|profit|loss"
keySentences = extractKeySen(articleSentences, searchPattern)
wordsPerSentences = getWordsPerSentences(articleSentences)


#analysing words
wordsPosTagged = nltk.pos_tag(articleWord)
articleWordsCleanse = cleanseWordList(wordsPosTagged)

#Generate wordcloud
seperator = " "
wordCloudFilePath = "results/wordcloud.png"
wordcloud = WordCloud(width = 1000, height=700, \
     background_color="salmon",colormap="Set3", collocations=False,).generate(seperator.join(articleWordsCleanse))
wordcloud.to_file(wordCloudFilePath)

#run sentiment analysis
sentimentResult = sentimentAnalyser.polarity_scores(articleTextRaw)

#colate Analyses into one dictionary 
finalResult = {
    "username": userName,
    "data":{
        "keySenetences": keySentences,
        "wordsPerSentence": round(wordsPerSentences, 1),
        "sentiment": sentimentResult,
        "wordCloudFilePath": wordCloudFilePath,
    },
    "metadata": {
        "sentencesAnalysed": len(articleSentences),
        "wordAnalysed": len(articleWordsCleanse),
    }
}

finalResultJson = json.dumps(finalResult, indent=4)
#print for testing
print(finalResult)


