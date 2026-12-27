package org.slf4j.helpers;
/** desktop-test classpath only: slf4j 2.0.9's internal reporter, which the bundled slf4j 2.0.7 lacks */
public final class Reporter { public static void warn(String s) {} public static void error(String s) {} public static void info(String s) {} public static void debug(String s) {} public static void error(String s, Throwable t) {} }
