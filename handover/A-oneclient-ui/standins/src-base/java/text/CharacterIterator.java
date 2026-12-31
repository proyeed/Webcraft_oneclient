package java.text;

/** Webcraft stand-in for the JDK interface (absent from Webcraft's browser JVM); same members. */
public interface CharacterIterator extends Cloneable {
    char DONE = '\uFFFF';
    char first();
    char last();
    char current();
    char next();
    char previous();
    char setIndex(int position);
    int getBeginIndex();
    int getEndIndex();
    int getIndex();
    Object clone();
}
