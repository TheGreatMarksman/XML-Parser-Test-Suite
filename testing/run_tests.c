#include <stdio.h>
#include <stdlib.h>   /* realloc, free, qsort */
#include <string.h>   /* strpbrk, strcmp, strdup, strlen */
#include <dirent.h>   /* DIR, opendir, readdir */
#include <libxml/parser.h>
#include <libxml/tree.h>
#include <libxml/xpath.h>
#include <libxml/debugXML.h>

// USAGE
// xpath_count(ctx, "count(//*)");        /* all elements */
// xpath_count(ctx, "count(//item)");     /* elements named item */
// xpath_count(ctx, "count(//@*)");       /* all attributes */
// xpath_count(ctx, "count(//text())");   /* text nodes */
// xpath_count(ctx, "count(//node())");   /* elements + text + comments + PIs (no attributes) */

/* Returns the count, or -1 on error. Works for count(...) or a plain path. */
static long xpath_count(xmlXPathContextPtr ctx, const char *expr) {
    xmlXPathObjectPtr res = xmlXPathEvalExpression((const xmlChar *)expr, ctx);
    if (!res) return -1;

    long n = -1;
    if (res->type == XPATH_NUMBER)
        n = (long)res->floatval;
    else if (res->type == XPATH_NODESET)
        n = res->nodesetval ? res->nodesetval->nodeNr : 0;

    xmlXPathFreeObject(res);
    return n;
}

int main(int argc, char **argv) {
    int debug = 1;

    FILE *dump = NULL;
    // Debug Dump
    if (debug){
        dump = fopen("data/results/libxml_dump.txt", "a");   /* "a" = append */
        if (!dump) { perror("fopen dump"); return 1; }
    }
    

    for (int i = 1; i < argc; i++) {
        const char *name = strrchr(argv[i], '/');
        name = name ? name + 1 : argv[i];          /* base name only */

        xmlDocPtr doc = xmlReadFile(argv[i], NULL,
            XML_PARSE_NOENT | XML_PARSE_NONET |
            XML_PARSE_NOERROR | XML_PARSE_NOWARNING);
        const char *note = "ok";

        if (!doc) {
            doc = xmlReadFile(argv[i], NULL,
                XML_PARSE_NOENT | XML_PARSE_NONET | XML_PARSE_HUGE |
                XML_PARSE_NOERROR | XML_PARSE_NOWARNING);
            if (doc)
                note = "ok with XML_PARSE_HUGE";   /* default limits were the problem */
        }

        if (!doc) {
            const xmlError *err = xmlGetLastError();
            char msg[200] = "parse error";
            if (err && err->message) {
                snprintf(msg, sizeof msg, "parse error: %s", err->message);
                for (char *p = msg; *p; p++)
                    if (*p == '\n' || *p == '\t') *p = ' ';   /* keep the TSV on one line */
            }
            printf("%s\tN/A\tN/A\t%s\n", name, msg);
            continue;
        }

        // Debug Dump
        if (debug) {
            xmlDebugDumpDocument(dump, doc);
        }

        xmlXPathContextPtr ctx = xmlXPathNewContext(doc);
        xmlXPathObjectPtr node_res  = ctx ? xmlXPathEvalExpression(
            (const xmlChar *)"count(//node())", ctx) : NULL;
        xmlXPathObjectPtr attr_res = ctx ? xmlXPathEvalExpression(
            (const xmlChar *)"count(//@*)", ctx) : NULL;

        if (node_res && node_res->type == XPATH_NUMBER &&
            attr_res && attr_res->type == XPATH_NUMBER)
            printf("%s\t%.0f\t%.0f\t%s\n", name, 
                node_res->floatval + 1,      /* +1 for document node */
                attr_res->floatval,          /* attributes */
                note);
        else
            printf("%s\tN/A\tN/A\txpath error\n", name);

        if (node_res)  xmlXPathFreeObject(node_res);
        if (attr_res) xmlXPathFreeObject(attr_res);
        if (ctx)  xmlXPathFreeContext(ctx);
        xmlFreeDoc(doc);
    }

    if (debug) fclose(dump);
    return 0;
}