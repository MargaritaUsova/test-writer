.PHONY: package
package:
	mkdir -p build
	COPYFILE_DISABLE=1 tar --exclude='.DS_Store' --exclude='._*' -czf build/test-writer-skills.tar.gz -C skills .
