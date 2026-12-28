# Selected lab output

These excerpts retain test results from two boots of the same VM. Launcher menus and prompts are omitted. Run the [access test](access_test.py) followed by the [directory checks](verify.sh) to repeat the exercise.

## First boot

~~~text
PASS: nonmember received NT_STATUS_ACCESS_DENIED
PASS: member downloaded matching file
PASS: nonmember received NT_STATUS_ACCESS_DENIED
Test account disabled
0 100 389 dc1.lab.example.test.
0 100 88 dc1.lab.example.test.
Checked 3694 objects (0 errors)
Directory checks passed
~~~

## Repeat boot

~~~text
PASS: nonmember received NT_STATUS_ACCESS_DENIED
PASS: member downloaded matching file
PASS: nonmember received NT_STATUS_ACCESS_DENIED
Test account disabled
0 100 389 dc1.lab.example.test.
0 100 88 dc1.lab.example.test.
Checked 3694 objects (0 errors)
Directory checks passed
~~~

## Account state after the repeat test

The userAccountControl value includes the disabled flag. The reader group contained only the baseline practice user.

~~~text
samba-tool user show access.check | grep userAccountControl
userAccountControl: 514

samba-tool group listmembers HandbookReaders
alex.lab
~~~
