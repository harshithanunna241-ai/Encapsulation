@IsTest
private class OrgRecordCollectorHandlerTest {
    @IsTest
    static void collectsAccountAndContactRecordsInOrg() {
        Account acc = new Account(Name = 'Test Org Account');
        insert acc;

        Contact con = new Contact(
            LastName = 'Test Contact',
            AccountId = acc.Id
        );
        insert con;

        Test.startTest();
        List<Account> accounts = OrgRecordCollectorHandler.collectOrgRecords();
        List<Contact> contacts = OrgRecordCollectorHandler.collectOrgContacts();
        Test.stopTest();

        System.assert(!accounts.isEmpty(), 'Expected Account records from the org.');
        System.assert(!contacts.isEmpty(), 'Expected Contact records from the org.');
    }

    @IsTest
    static void triggerCollectsAccountsAfterInsert() {
        Test.startTest();
        insert new Account(Name = 'Triggered Org Account');
        Test.stopTest();

        List<Account> accounts = [SELECT Id FROM Account WHERE Name = 'Triggered Org Account'];
        System.assertEquals(1, accounts.size(), 'Trigger should allow the Account insert.');
    }
}
